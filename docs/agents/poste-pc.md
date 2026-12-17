# Poste PC du propriétaire : poste de développement

**Depuis le 01/12/2026** (décision du propriétaire), tout le développement se fait en local sur ce PC, avec Claude Code (application de bureau) ouvert sur `C:\simulafoot`. Les sessions cloud ne servent plus. Jusqu'au 30/11/2026, le PC ne faisait que des séries de matchs en renfort du cloud ; ce mode est décrit en fin de fichier, pour mémoire.

## Le poste

- Windows 11, 20 processeurs logiques, dépôt cloné dans `C:\simulafoot`. Shells : Windows PowerShell 5.1 (verrou de commit, `valider-etape`) et Git Bash.
- Le Contrôle intelligent des applications de Windows bloque les exécutables non signés, dont le lanceur `python.exe` que `uv` met dans `.venv`. L'environnement a donc été créé avec le Python 3.12 officiel (signé) : `py -3.12 -m venv .venv` puis `uv sync`. En conséquence :
  - toujours `.venv\Scripts\python.exe -m <module>`, jamais `uv run` ni `pytest.exe` ;
  - tests (PowerShell) : `$env:PYTHONHASHSEED=0; .venv\Scripts\python.exe -m pytest tests -q -p no:cacheprovider` ;
  - les scripts se lancent comme modules : `.venv\Scripts\python.exe -m scripts.bench_series …`.
- Application : double-clic sur `simulafoot.bat` (racine du dépôt) : il affiche la branche et le dernier commit, lance l'API (`.venv\Scripts\python.exe -m uvicorn`, port 8000) et l'UI (`npm run dev`, port 5173) dans deux fenêtres, puis ouvre le navigateur. Il montre l'état du dossier tel qu'il est (branche en cours et modifications non commitées comprises) ; pour suivre l'avancement, c'est la branche de travail (aujourd'hui `claude/fusion-sur-main`). Fermer les deux fenêtres pour arrêter.

## Vitesse des séries et des sondes (règles du 17/12/2026)

Constat du 17/12/2026 (ticket `v2-realisme/L53c`) : la sonde `L53c-entree.py` sur 200 matchs à 18 processus a démarré à 17,9 cœurs effectifs, puis est tombée à 3 à 4,7 cœurs. Cause : la mémoire vive (15,4 Go) était pleine, avec environ 2 Go engagés par processus, soit 36 Go pour 18 processus. Il restait 1 Go libre, 10,5 Go étaient passés dans le fichier d'échange, avec environ 230 000 pages par seconde. Le processeur n'était pas bridé : alimentation sur « Meilleures performances », fréquence au maximum, aucun autre programme lourd. La sonde « avant » du même ticket a duré 6 h au lieu d'environ 30 min, très probablement pour la même raison. Le facteur limitant du poste est donc la **mémoire**, pas le nombre de cœurs.

1. **Nombre de processus.** Prendre le plus petit de trois nombres :
   - le plafond fixé par le propriétaire (aujourd'hui 18) ;
   - la mémoire : (mémoire disponible au lancement − 2 Go de marge) ÷ pic par processus du script, arrondi vers le bas ;
   - le nombre de matchs.

   La mémoire disponible au lancement se lit avec `(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory`, en Ko.
2. **Pic par processus.** Il se lit dans le tableau ci-dessous. Pour un script nouveau, modifié ou absent du tableau, le mesurer avant la grande série, sur la petite série qui la précède ou sur 2 matchs à 1 processus. La mesure est le plus grand `PeakPagedMemorySize64` des processus `python` à la fin des matchs. Inscrire ensuite la valeur dans le tableau.
3. **Contrôle en cours de route.** Faire le premier contrôle 5 minutes après le lancement, puis un à chaque point d'étape. Mesurer :
   - les cœurs effectifs : écart du temps processeur cumulé des processus `python` sur 20 s, divisé par 20 ;
   - la mémoire libre.

   Le calcul est sain si les cœurs effectifs atteignent au moins 80 % du nombre de processus et s'il reste plus de 1 Go libre. Sinon, la machine sature.
   - Avant la moitié de la série : arrêter sa propre tâche, puis relancer avec moins de processus, nombre recalculé sur le pic observé.
   - Après la moitié : laisser finir et noter le ralentissement dans le ticket.
Tant que la mémoire d'un processus grandit d'un match à l'autre (`L159`), une série longue se joue en tranches (`--debut`) de quelques matchs par processus (3 au `L53c`), pour que chaque tranche reparte de processus neufs.
4. **Avant de lancer.**
   - Garder le PC éveillé (demande de l'application, jusqu'à la fin de la session).
   - Un seul travail lourd à la fois.
   - Annoncer la durée calculée avec le nombre réel de processus.
   - Au-delà d'environ 1 h, découper la série en tranches avec `--debut` (règle de `CLAUDE.md`), pour qu'une interruption ne perde qu'une tranche.

| Script | Pic par processus | Mesure |
|---|---|---|
| `.scratch/v2-realisme/mesures/L53c-entree.py` | grandit à chaque match joué par le même processus : environ 1,0 Go au 1er match, 1,2 Go au 3e, 2,0 à 2,3 Go vers le 7e, plus de 3 Go au 11e | 17/12/2026 ; en tranches de 36 matchs à 12 processus (3 matchs par processus, processus neufs à chaque tranche) : 12 cœurs effectifs, environ 7 min par tranche |
| `scripts.bench_series` | environ 1,3 Go (2 matchs sur 1 processus) ; croissance au-delà de 2 matchs non mesurée | 17/12/2026, 4,4 min pour 2 matchs |
| `scripts/sonde_trace_sans_ballon.py` | à mesurer | — |
| `scripts/sonde_hauteur_ligne.py` | à mesurer | — |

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
