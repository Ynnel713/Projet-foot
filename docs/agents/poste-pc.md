# Poste PC du propriétaire : poste de développement

**Du 01/12/2026 au 27/12/2026.** Depuis le 27/12/2026, le développement se fait en session cloud : `docs/agents/poste-cloud.md` (DEC-301). Aucune série ne se joue plus sur le PC. Ce fichier garde les règles de méthode des séries et des sondes, et sert si le propriétaire rouvre ce poste.

**Depuis le 01/12/2026** (décision du propriétaire), tout le développement se fait en local sur ce PC, avec Claude Code (application de bureau) ouvert sur `C:\simulafoot`. Les sessions cloud ne servent plus. Jusqu'au 30/11/2026, le PC ne faisait que des séries de matchs en renfort du cloud ; ce mode est décrit en fin de fichier, pour mémoire.

## Le poste

- Windows 11, 20 processeurs logiques, dépôt cloné dans `C:\simulafoot`. Shells : Windows PowerShell 5.1 (verrou de commit, `valider-etape`) et Git Bash.
- Le Contrôle intelligent des applications de Windows bloque les exécutables non signés, dont le lanceur `python.exe` que `uv` met dans `.venv`. L'environnement a donc été créé avec le Python 3.12 officiel (signé) : `py -3.12 -m venv .venv` puis `uv sync`. En conséquence :
  - toujours `.venv\Scripts\python.exe -m <module>`, jamais `uv run` ni `pytest.exe` ;
  - tests (PowerShell) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider` ;
  - les scripts se lancent comme modules : `.venv\Scripts\python.exe -m scripts.bench_series …`.
- Application : double-clic sur `simulafoot.bat` (racine du dépôt) : il affiche la branche et le dernier commit, lance l'API (`.venv\Scripts\python.exe -m uvicorn`, port 8000) et l'UI (`npm run dev`, port 5173) dans deux fenêtres, puis ouvre le navigateur. Il montre l'état du dossier tel qu'il est (branche en cours et modifications non commitées comprises) ; pour suivre l'avancement, c'est la branche de travail (aujourd'hui `claude/fusion-sur-main`). Fermer les deux fenêtres pour arrêter.

## Vitesse des séries et des sondes (règles du 17/12/2026, tickets `v2-realisme/L53c` et `L159`)

**Constat** (17/12/2026, `L53c`) : la sonde `L53c-entree.py` sur 200 matchs à 18 processus a démarré à 17,9 cœurs effectifs, puis est tombée à 3 à 4,7. La mémoire vive (15,4 Go) était pleine : environ 2 Go engagés par processus, 10,5 Go dans le fichier d'échange. La sonde « avant » du même ticket a duré 6 h au lieu d'environ 30 min.

**Causes et corrections** (`L159`) :
- environ 610 Mo réservés par chaque processus dès l'import du moteur, par les fils de calcul de numpy (OpenBLAS, chargé par pandas) : un seul fil par processus (`scripts/processus.py`, `tests/conftest.py`) ;
- environ 180 Mo de plus à chaque match, par un cache sans limite du moteur (`movement._lerp`) : cache borné.

Résultats identiques au bit près. Depuis, un processus engage environ 110 Mo au départ et 240 à 260 Mo en jouant, sans croissance d'un match à l'autre. Essai du 17/12/2026 : `bench_series` 36 matchs à 18 processus, 17,9 cœurs effectifs et 5 Go encore libres. Le poste n'est donc plus limité par la mémoire à 18 processus.

1. **Nombre de processus** : le plafond fixé par le propriétaire (aujourd'hui 18), sans dépasser le nombre de matchs. La mémoire ne limite plus : 18 × 0,26 Go ≈ 4,7 Go. Elle redevient la limite si le pic par processus d'un script dépasse environ (mémoire libre − 2 Go) ÷ 18, soit environ 0,4 Go avec 9 Go libres. Dans ce cas, prendre (mémoire libre − 2 Go) ÷ pic par processus.
2. **Tout script de mesure qui joue des matchs importe `scripts.processus` en premier** (`import scripts.processus  # noqa: F401`, avant `v2engine` et `ligue1sim`). C'est le cas de `bench_series`, `sonde_hauteur_ligne` et `sonde_trace_sans_ballon`. Une sonde de `.scratch/` qui importe `scripts.sonde_hauteur_ligne` après `ligue1sim` ne l'a pas : poser la ligne en tête, ou lancer avec `$env:OPENBLAS_NUM_THREADS=1`. Sans elle, compter environ 610 Mo de plus par processus.
3. **Pic par processus** : il se lit dans le tableau ci-dessous. Pour un script nouveau ou modifié, le relever sur sa première petite série : le plus grand `PagedMemorySize64` des processus `python`.
4. **Contrôle en cours de route** : 5 minutes après le lancement, puis à chaque point d'étape, mesurer :
   - les cœurs effectifs : écart du temps processeur cumulé des processus `python` sur 20 s, divisé par 20 ;
   - la mémoire libre.

   Le calcul est sain si les cœurs effectifs atteignent au moins 80 % du nombre de processus et s'il reste plus de 1 Go libre. Sinon, la machine sature :
   - avant la moitié de la série : arrêter sa propre tâche et relancer avec moins de processus ;
   - après la moitié : laisser finir et noter le ralentissement dans le ticket.
5. **Avant de lancer** :
   - garder le PC éveillé (demande de l'application, jusqu'à la fin de la session) ;
   - un seul travail lourd à la fois ;
   - annoncer la durée calculée avec le nombre réel de processus ;
   - au-delà d'environ 1 h, découper la série en tranches avec `--debut` (règle de `CLAUDE.md`).
   - **validation de la sonde faite et écrite au ticket** (règle du 20/12/2026, DEC-185, détail : `docs/agents/portes.md`, section « Validation des sondes de comportement avant série ») : sonde passée sur l'ancien moteur, cas vérifiés à la main, chiffres connus de la base retrouvés ; chaque catégorie et chaque seuil atteignable sur données réelles ; l'essai de 2 matchs n'a fixé ni seuil, ni critère, ni règle ; toute correction d'instrument écrite au ticket (DEC) avec l'essai vu signalé, séries échouées archivées ; aucun comportement absent du moteur simulé par la sonde sans le dire (sinon dette nommée) ; effet attendu à l'écran et indicateur qui le mesure écrits au ticket en une ligne, l'indicateur qui décide du verdict mesurant cet effet et non un proxy géométrique (proxy seulement déclaré et accompagné d'un indicateur direct, par exemple direction, pertes ; un indicateur incapable de distinguer l'effet visé ne fonde ni retrait ni validation ; DEC-187). Sans elle, pas de série.

| Script | Pic par processus | Mesure |
|---|---|---|
| `scripts.bench_series` | processus de calcul : environ 0,22 Go (36 matchs à 18 processus, 5,7 min) ; 0,26 Go seul (4 matchs à la suite sur 1 processus, sans croissance) ; processus principal : environ 0,7 Go (il garde toutes les valeurs brutes) | 17/12/2026, après le `L159` ; avant : environ 1,3 Go pour 2 matchs, puis environ 180 Mo de plus par match |
| `.scratch/v2-realisme/mesures/L53c-entree.py` | avant le `L159` : environ 1,0 Go au 1er match, puis environ 0,2 Go de plus par match (plus de 3 Go au 11e) ; après : à relever (elle n'importe pas `scripts.processus` en premier) | 17/12/2026 |
| `scripts/sonde_trace_sans_ballon.py`, `scripts/sonde_hauteur_ligne.py` | non relevés ; mêmes corrections que `bench_series` | — |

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
