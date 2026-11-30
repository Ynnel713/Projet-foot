# Poste PC du propriétaire : séries de matchs en renfort du cloud

Option, jamais une dépendance : le PC n'est pas toujours allumé. Sans lui, tout se fait dans la session cloud, comme avant.

## Question au début de chaque ticket

Avant de commencer un ticket (avec l'annonce de l'estimation, `CLAUDE.md`), demander au propriétaire : « PC disponible pour ce ticket ? ».
- **Non**, ou pas de réponse : tout dans le cloud. Rien d'autre ne change.
- **Oui** : prévoir quelles séries de matchs partent sur le PC (voir « Répartition ») et le noter dans le ticket, avec l'estimation. Si le PC s'éteint en cours de ticket, les séries restantes reprennent dans le cloud.

## Fonctionnement : mode manuel

La session cloud ne lance rien elle-même sur le PC : le 30/11/2026, le dossier ajouté à Remote Control (application de bureau Claude) était visible mais refusé aux sessions cloud, sans raison donnée (`list_computer_folders` : `not_available`). La session donne donc les commandes, le propriétaire les lance dans PowerShell et colle la sortie. Si un jour `list_computer_folders` propose le dossier, `request_computer_folder` permet de les lancer directement.

## Le poste

- Windows, 20 processeurs logiques, dépôt cloné dans `C:\simulafoot` (branche `main`). Sert à faire tourner des matchs et à regarder l'application, **jamais à développer** (`CLAUDE.md` : développement en session cloud).
- Le Contrôle intelligent des applications de Windows bloque les exécutables non signés, dont le lanceur `python.exe` que `uv` met dans `.venv`. L'environnement a donc été créé avec le Python 3.12 officiel (signé) : `py -3.12 -m venv .venv` puis `uv sync`. En conséquence :
  - toujours `.venv\Scripts\python.exe -m <module>`, jamais `uv run` ni `pytest.exe` ;
  - les scripts se lancent comme modules : `.venv\Scripts\python.exe -m scripts.bench_series …`.
- Application : `.venv\Scripts\python.exe -m uvicorn api.main:app --port 8000` dans une fenêtre, `npm run dev` dans `ui\` dans une autre (pas `simulafoot.bat`, qui passe par `uv run`).

## Répartition

| Sur le PC | Dans le cloud seulement |
|---|---|
| Séries statistiques (`bench_series`, `measure_v2`, …), en lot entier ou en partie (`--debut`) | Suite pytest et son compte attendu |
| Comparaisons avant/après, **avant et après sur le PC tous deux** | Empreintes de déterminisme (point 3 de « Terminer une tâche ») |
| | Toute valeur exacte citée comme référence dans un ticket ou un test |

Raison : à graine égale, un match n'est pas identique au bit près entre Windows et Linux (bibliothèque mathématique du système, écarts amplifiés au fil du match), mais les moyennes concordent (vérification ci-dessous). Un match du PC vaut un autre tirage : mêler des lots des deux machines convient à une moyenne, pas à une comparaison avant/après.

Chaque rapport indique la machine de chaque mesure (« PC » ou « cloud »).

## Avant chaque série sur le PC

1. Se placer sur le commit attendu, que la session donne (lu dans `git log`) : `git fetch origin` puis `git checkout <commit>` ; vérifier avec `git log --oneline -1`. Le clone part de `main`, mais le travail en cours est poussé sur la branche de la session, pas sur `main` : un simple `git pull` sur `main` ne suffit pas toujours.
2. Code pas encore commité (le verrou interdit le commit avant la clôture) : la session écrit le diff dans son scratchpad et l'envoie au propriétaire (`SendUserFile`), qui l'enregistre dans `C:\simulafoot` puis lance `git apply <fichier>`. Après la série : `git apply -R <fichier>`, qui retire aussi les fichiers nouveaux créés par le diff (`git checkout -- .` les laisserait en place et ferait échouer le `git apply` ou le `git pull` suivant). Pas de `git clean` : il effacerait aussi les résultats `.json` des séries, non suivis.
3. Les fichiers de résultats (`--json`) sont écrits dans le dossier courant, `C:\simulafoot` ; la session n'y a pas accès, d'où le retour par sortie collée.

## Retour des résultats

Le JSON d'une série est trop long à coller. La session fournit un court programme qui imprime seulement les valeurs utiles, passé à Python par une chaîne PowerShell (`@' … '@ | .venv\Scripts\python.exe -`). Ce programme ne doit contenir **aucun caractère accentué** : PowerShell les remplace par `?` en les envoyant à Python. On retrouve les clés accentuées en les normalisant :

```python
import json, unicodedata
a = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
p = json.load(open("serie.json", encoding="utf-8"))["par match"]
m = {a(k): v for k, v in p.items()}   # m["passes reussies (part)"], ...
```

## Mémoire du cloud

Le conteneur cloud a 16 Go : `bench_series 100 --processus 4` y a été tué par manque de mémoire (processus principal à 3,3 Go). Dans le cloud, lancer les grandes séries par lots de 25 (`--debut 0`, `25`, `50`, `75`), puis réunir les listes « par match ». Le PC fait 100 matchs d'un coup.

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
