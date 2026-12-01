# Poste PC du propriétaire : poste de développement

**Depuis le 01/12/2026** (décision du propriétaire), tout le développement se fait en local sur ce PC, avec Claude Code (application de bureau) ouvert sur `C:\simulafoot`. Les sessions cloud ne servent plus. Jusqu'au 30/11/2026, le PC ne faisait que des séries de matchs en renfort du cloud ; ce mode est décrit en fin de fichier, pour mémoire.

## Le poste

- Windows 11, 20 processeurs logiques, dépôt cloné dans `C:\simulafoot`. Shells : Windows PowerShell 5.1 (verrou de commit, `valider-etape`) et Git Bash.
- Le Contrôle intelligent des applications de Windows bloque les exécutables non signés, dont le lanceur `python.exe` que `uv` met dans `.venv`. L'environnement a donc été créé avec le Python 3.12 officiel (signé) : `py -3.12 -m venv .venv` puis `uv sync`. En conséquence :
  - toujours `.venv\Scripts\python.exe -m <module>`, jamais `uv run` ni `pytest.exe` ;
  - tests (PowerShell) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider` ;
  - les scripts se lancent comme modules : `.venv\Scripts\python.exe -m scripts.bench_series …`.
- Application : double-clic sur `simulafoot.bat` (racine du dépôt) : il affiche la branche et le dernier commit, lance l'API (`.venv\Scripts\python.exe -m uvicorn`, port 8000) et l'UI (`npm run dev`, port 5173) dans deux fenêtres, puis ouvre le navigateur. Il montre l'état du dossier tel qu'il est (branche en cours et modifications non commitées comprises) ; pour suivre l'avancement, c'est la branche de travail (aujourd'hui `claude/fusion-sur-main`). Fermer les deux fenêtres pour arrêter.

## Empreintes et références : Linux contre Windows

À graine égale, un match n'est pas identique au bit près entre Windows et Linux (bibliothèque mathématique du système, écarts amplifiés au fil du match), mais les moyennes concordent (vérification ci-dessous). En conséquence :
- les empreintes de déterminisme et les valeurs exactes citées avant le 01/12/2026 (tickets, tests, compte attendu de la suite) viennent du cloud Linux : ne pas les comparer à celles du PC ;
- déterminisme (point 3 de « Terminer une tâche ») : deux exécutions sur le PC, mêmes empreintes ;
- comparaisons avant/après : les deux séries sur la même machine ;
- chaque rapport indique la machine de chaque mesure (« PC » ou « cloud »).

## Code pas encore commité pendant une série

Le verrou interdit le commit avant la clôture. Pour une série « avant » sur la révision de base : un worktree de cette révision (`git worktree add <dossier> <commit>`), ou `git stash` / diff enregistré et `git apply -R <fichier>` puis `git apply <fichier>` (`-R` retire aussi les fichiers nouveaux du diff). Pas de `git clean` : il effacerait aussi les résultats `.json` des séries, non suivis.

## Lire les résultats

Le JSON d'une série est long : un court programme imprime les valeurs utiles. Passé à Python par une chaîne PowerShell (`@' … '@ | .venv\Scripts\python.exe -`), il ne doit contenir **aucun caractère accentué** : PowerShell les remplace par `?`. Depuis Git Bash, un fichier écrit par heredoc et `PYTHONIOENCODING=utf-8` gardent les accents. Sinon, on retrouve les clés accentuées en les normalisant :

```python
import json, unicodedata
a = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
p = json.load(open("serie.json", encoding="utf-8"))["par match"]
m = {a(k): v for k, v in p.items()}   # m["passes reussies (part)"], ...
```

## Pour mémoire : le mode « renfort du cloud » (30/11/2026)

Avant le 01/12/2026, le développement se faisait en session cloud Linux et le PC (« jamais à développer ») ne faisait que des séries statistiques, lancées à la main par le propriétaire sur les commandes de la session (le dossier Remote Control était refusé aux sessions cloud), suite pytest, empreintes et valeurs de référence restant au cloud.

Mémoire du cloud : le conteneur cloud a 16 Go : `bench_series 100 --processus 4` y a été tué par manque de mémoire (processus principal à 3,3 Go). Dans le cloud, lancer les grandes séries par lots de 25 (`--debut 0`, `25`, `50`, `75`), puis réunir les listes « par match ». Le PC fait 100 matchs d'un coup.

## Vérification du 30/11/2026

Commit `6811dc0`, numpy 2.5.1 des deux côtés ; Python 3.12.10 (PC), 3.12.3 (cloud).

- 4 matchs, graines 0 à 3 : empreintes différentes entre PC et cloud ; dans le cloud, deux exécutions (avec et sans `PYTHONHASHSEED=0`) donnent les mêmes empreintes.
- 100 matchs, graines 0 à 99, `bench_series` (PC : un lot, `--processus 19`, environ 10 min ; cloud : 4 lots de 25, `--processus 4`, 54 min). Moyennes par match, écart réduit z = (PC − cloud) / √(s²_PC/100 + s²_cloud/100) :

| Indicateur | Cloud | PC | z |
|---|---|---|---|
| buts par match | 4,67 | 4,31 | −1,17 |
| tirs par équipe | 14,265 | 14,305 | 0,09 |
| tirs cadrés (part) | 0,3765 | 0,376 | −0,04 |
| passes par match | 1 347,66 | 1 341,11 | −0,78 |
| passes réussies (part) | 0,8252 | 0,8245 | −0,46 |
| passes longues (part) | 0,0344 | 0,0346 | 0,15 |
| passes par possession | 4,6734 | 4,6483 | −0,67 |
| tacles par match | 43,66 | 42,73 | −0,99 |
| fautes par match | 21,14 | 20,67 | −0,70 |
| corners par match | 3,63 | 4,04 | 1,49 |
| hors-jeu par match | 3,89 | 4,09 | 0,68 |
| sprints par joueur et par match | 16,3995 | 16,539 | 0,25 |
| distance au-dessus de 25 km/h (part) | 0,0235 | 0,0237 | 0,29 |
| distance moyenne du gardien à son but (m) | 11,8378 | 11,8336 | −0,11 |

Les 14 écarts restent sous 2 en valeur absolue (le plus grand : 1,49) : écarts de hasard, machines interchangeables pour les séries statistiques. À refaire si le PC change de version de Python ou de numpy.
