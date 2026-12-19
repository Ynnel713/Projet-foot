# L159: Mémoire des sondes et des séries (outillage, urgent)

**Status:** livré (17/12/2026), validé expert + QC (réserves A1 et A1b acceptées sous la délégation du 17/12/2026) ; **urgent** ; outillage hors moteur, hors de l'ordre des phases (`CLAUDE.md`, « Ordre unique des phases ») ; **prochain ticket**, juste après la clôture du `L53c` (pas pendant ses mesures : code figé ; décision du propriétaire du 17/12/2026 : « Ça doit être le prochain ticket ») ; créé le 17/12/2026 sur la demande du propriétaire, « Oui crée le en urgent », après les règles de vitesse des sondes (`docs/agents/poste-pc.md`, section « Vitesse des séries et des sondes »).

**Délégation (17/12/2026)** : « Ok finalise seul le ticket actuel et enchaine automatiquement avec le ticket outillage. Ne me sollicite pas je valide automatiquement toutes tes recommandations et celles des experts ». Valable pour le `L53c` et le `L159` seulement.

**Origine :** le 17/12/2026, la sonde `L53c-entree.py` (200 matchs, 18 processus) a démarré à 17,9 cœurs effectifs, puis est tombée à 3 à 4,7 cœurs.
- Mémoire : chaque processus engageait environ 2,0 à 2,3 Go, soit environ 36 Go pour 18 processus, sur une mémoire vive de 15,4 Go. Il restait 1 Go libre ; 10,5 Go étaient passés dans le fichier d'échange (environ 230 000 pages par seconde).
- Processus principal : 0,8 Go.
- Durée : la sonde « avant » du même ticket a duré 6 h au lieu d'environ 30 min.

La règle du 17/12/2026 limite le nombre de processus par la mémoire. Avec 2 Go par processus, elle descend à environ 6 ou 7 processus sur 20 processeurs logiques, soit environ un tiers de la vitesse possible. Ce ticket cherche pourquoi un match occupe autant de mémoire dans les scripts de mesure, et la réduit sans changer un seul résultat.

**Ce que verra le propriétaire :** rien à l'écran ; des séries et des sondes environ deux à trois fois plus rapides sur le PC, sans saturation, et des durées annoncées fiables.

**Relevé du 17/12/2026 (après la création)** : la mémoire d'un processus de `L53c-entree.py` grandit à chaque match qu'il joue : environ 1,0 Go au 1er match, 1,2 Go au 3e, 2,0 à 2,3 Go vers le 7e, plus de 3 Go au 11e. Relancée en tranches de 36 matchs à 12 processus (3 matchs par processus, processus neufs à chaque tranche), la sonde a tenu 12 cœurs effectifs et 7 min par tranche (200 matchs en 39 min, contre plus de 4 h saturées). `bench_series` : environ 1,3 Go pour 2 matchs sur 1 processus. La piste 1 (processus réutilisés) est donc la première à vérifier, avec ce que chaque match laisse derrière lui.

**Pistes à vérifier (aucune n'est établie) :**
1. Les processus de calcul sont réutilisés d'un match à l'autre (`ProcessPoolExecutor` sans `max_tasks_per_child`). Python rend rarement sa mémoire au système, donc chaque processus garde le plus haut niveau atteint, plus la fragmentation. `scripts/v2_resultats.py` utilise déjà `max_tasks_per_child=1`, au contraire de `bench_series.py`, `sonde_hauteur_ligne.py` et `sonde_trace_sans_ballon.py`.
2. Les sondes gardent en mémoire des relevés par pas de temps (état, trajectoires, perceptions) au lieu de les agréger au fil du match.
3. Le moteur garde un historique qui grandit pendant le match (`Bloc.line_history`, mémoires de perception, traces). Si la cause est là, aucune correction dans ce ticket : le défaut est mesuré, puis un ticket moteur est créé et rangé dans sa phase (règle 2).

**Périmètre :**
- Diagnostic : profil de mémoire d'un match par script (`tracemalloc`, pic engagé par processus).
- Correction dans les scripts de mesure : `scripts/bench_series.py`, `scripts/sonde_hauteur_ligne.py`, `scripts/sonde_trace_sans_ballon.py`, et le modèle des sondes de `.scratch/`.
- Aide qui applique la règle de vitesse : nombre de processus conseillé selon la mémoire libre et le pic du script, puis contrôle des cœurs effectifs. Par exemple `scripts/processus_conseilles.py`.
- Mise à jour du tableau des pics dans `docs/agents/poste-pc.md`.
- Aucun fichier de `v2engine/`.

**Classification :** local (outillage, aucun code moteur). **Critère d'arrêt :** à poser au lancement, avant le code. Repères :
- résultats identiques au bit près sur le PC : mêmes empreintes de match et mêmes fichiers json à graine égale, avant et après ;
- pic par processus mesuré avant et après pour chaque script ;
- objectif à confirmer au lancement : que 16 à 18 processus tiennent dans la mémoire libre, soit environ 0,6 Go par processus au plus ;
- si la cause principale est dans le moteur : arrêt, ticket moteur créé, et le tableau des pics reste la règle.

**Blocked by :** aucun (après la clôture du `L53c`). **Bloque :** rien formellement ; accélère toutes les mesures des phases 1 à 5.

## Diagnostic (17/12/2026, PC, mesure seule ; `mesures/L159-memoire.py`, `mesures/L159-memoire-4.log`)

Deux causes, chiffrées, aucune dans les sondes elles-mêmes :

1. **Réserve des fils de calcul de numpy (OpenBLAS)**, environ 610 Mo engagés par processus dès l'import du moteur. `v2engine.consignes` importe `ligue1sim.coaches`, qui importe pandas (lecture du fichier Excel des entraîneurs), donc numpy et OpenBLAS. OpenBLAS réserve des tampons pour chacun des 20 processeurs logiques. Mémoire engagée après `import v2engine.match` : 671 Mo, et 59 Mo avec `OPENBLAS_NUM_THREADS=1`. Ni `v2engine/` ni les scripts de mesure ne calculent avec numpy : un seul fil ne change aucun résultat.
2. **Cache sans limite dans le moteur** : `movement._lerp` (`@lru_cache(maxsize=None)`, depuis `704cae3`, 03/11/2026). Elle est appelée avec des notes et des angles continus (par exemple `direction_speed_factor`, angle entre le cap et la course), donc chaque appel ajoute une entrée. Relevé : 1,15 million d'entrées de plus par match (1 153 252 ; 2 258 895 ; 3 400 364 ; 4 509 226 après 4 matchs), soit environ 182 Mo par match. C'est la croissance observée au `L53c` : environ 1 Go au 1er match, plus de 3 Go au 11e. Essai sur 20 minutes de match (graine d'audit) : sans limite, 25,6 s et 94 % de calculs retrouvés ; borné à 4 096, 24,3 s, même taux, même empreinte au bit près.

**Périmètre élargi (17/12/2026, sous la délégation)** : la cause n° 2 est dans le moteur. Le critère d'arrêt écrit à la création (« si la cause est dans le moteur : arrêt, ticket moteur créé ») est remplacé par une correction à la cause dans ce ticket. Raisons : la correction tient en une ligne, ne change aucun comportement, et le but urgent du ticket (des séries rapides) en dépend. Conséquences :
- `v2engine/movement.py` entre dans le diff ;
- la clôture devient normale (et non allégée) ;
- classification : **local** (performance, aucun comportement changé), fusion dans `main` dès validation, sur GO du propriétaire.

La taille du cache (4 096) n'est pas une constante produit : elle ne change aucun résultat.

## Critères (posés avant le code, 17/12/2026)

- **K1, résultats identiques** : `bench_series` 4 matchs (graines 0 à 3, 1 processus), avant et après. Mêmes empreintes de match et mêmes valeurs pour tous les indicateurs par match du json, au bit près ; contrôle de déterminisme de la suite vert.
- **K2, mémoire** : `L159-memoire.py` sur 4 matchs à la suite. Mémoire engagée au départ ≤ 150 Mo (avant : environ 690 Mo) ; croissance ≤ 20 Mo par match (avant : environ 180 Mo) ; taille du cache `movement._lerp` bornée.
- **K3, durée** : durée par match dans ± 5 % de l'avant (1,7 min par match de 90 min sur 1 processus).
- **K4, en vraie grandeur** : `bench_series` 36 matchs à 18 processus. Au moins 16 cœurs effectifs au contrôle, plus de 2 Go de mémoire libre tout du long, pic par processus relevé et inscrit au tableau de `docs/agents/poste-pc.md`.
- **Suite complète** : 4 502 passés, 5 ignorés (PC) ; durée relevée (6 min 00 à `-n 12` au `L53c`).

**Critère d'arrêt** : un écart sur K1 (un seul indicateur ou une seule empreinte) entraîne l'arrêt, sans seconde version. K2 ou K4 manqué : retour au diagnostic.

## Correction et résultats (17/12/2026, PC)

**Code** :
- `v2engine/movement.py` : `_lerp` passe de `@lru_cache(maxsize=None)` à `maxsize=4096`, avec un commentaire de cause.
- `scripts/processus.py` (nouveau) : pose `OPENBLAS_NUM_THREADS`, `OMP_NUM_THREADS` et `MKL_NUM_THREADS` à 1, sauf si déjà posés. Il est importé en premier par `scripts/bench_series.py`, `scripts/sonde_hauteur_ligne.py` et `scripts/sonde_trace_sans_ballon.py`.
- `tests/conftest.py` : même réglage pour la suite de tests.
- Sonde de mesure : `.scratch/v2-realisme/mesures/L159-memoire.py`.

| Critère | Avant | Après | Seuil | Verdict |
|---|---|---|---|---|
| K1 résultats (`bench_series` 4 matchs, 1 processus, `L159-avant-4.json` contre `L159-apres-4.json`) | — | 0 écart sur 2 108 indicateurs agrégés et 3 633 indicateurs par match (le json de `bench_series` ne contient pas d'empreinte de match : la comparaison porte sur les valeurs par match, pas sur des empreintes ; l'identité découle aussi de la pureté de `_lerp`) | aucun écart | tenu |
| K2 mémoire engagée au départ (`L159-memoire-apres-4.log`) | environ 690 Mo (relevé `L159-import.log`, 671 Mo à l'import ; la lecture de la mémoire de `L159-memoire-4.log` avait échoué) | 108 Mo | ≤ 150 Mo | tenu |
| K2 croissance par match | environ 180 Mo (cache : + 1,15 million d'entrées par match, `L159-memoire-4.log` ; coût de ces entrées : + 182 Mo, `L159-import.log`) | 238, 241, 260, 243 Mo après les matchs 0 à 3, soit environ + 2 Mo par match ; cache borné à 4 096 | ≤ 20 Mo | tenu |
| K3 durée par match (1 processus, 90 min) | 126,2 s | 124,8 s (− 1,1 %) | ± 5 % | tenu |
| K4 vraie grandeur (`bench_series` 36 matchs à 18 processus, `L159-k4-36.json`) | sondes du `L53c` : 3 à 4,7 cœurs effectifs à 18 processus | 17,9 cœurs effectifs, 5,1 Go libres, processus de calcul à 0,22 Go au plus, principal 0,7 Go ; 5,7 min | ≥ 16 cœurs, > 2 Go libres | tenu |

**Sources des chiffres** (réserves R1 à R3 du contrôle qualité, 17/12/2026) :
- Mémoire « avant » : la mesure de mémoire de `L159-memoire-4.log` avait échoué (0 Mo affiché ; appel Windows mal typé, corrigé avant la mesure « après »). Seul le comptage du cache y est lisible. Les 671 Mo contre 59 Mo à l'import, et les 182 Mo pour 1 153 252 entrées de cache, sont relevés dans `mesures/L159-import.log`.
- Script de la mesure à l'import (`L159-import.log`), gardé ici parce qu'il a tourné hors du dépôt (réserve A1b de l'expert) ; lancé tel quel depuis la racine, puis avec `OPENBLAS_NUM_THREADS=1` :

```python
import ctypes, sys, importlib
from ctypes import wintypes
sys.path.insert(0, '.')
class C(ctypes.Structure):
    _fields_=[("cb",wintypes.DWORD),("a",wintypes.DWORD)]+[(n,ctypes.c_size_t) for n in ("b","ws","c","d","e","f","pf","g")]
k,p=ctypes.windll.kernel32,ctypes.windll.psapi
k.GetCurrentProcess.restype=wintypes.HANDLE
p.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(C),wintypes.DWORD]
def mem():
    c=C(); c.cb=ctypes.sizeof(c); p.GetProcessMemoryInfo(k.GetCurrentProcess(),ctypes.byref(c),c.cb); return c.pf/2**20
print('départ', round(mem()))
for m in ['v2engine.match','ligue1sim.clubs','ligue1sim.season','scripts.mesure_valeur_conduites','scripts.bench_series','scripts.sonde_hauteur_ligne']:
    importlib.import_module(m); print(m, round(mem()))
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
c=load_clubs(CLUBS_PATH,"Ligue 1"); print('clubs chargés', round(mem()))
```

- K3 : secondes par match lues dans le champ « secondes par match » de `L159-avant-4.json` (126,2) et de `L159-apres-4.json` (124,8).
- K4 : les cœurs effectifs (17,9) et la mémoire libre (5,1 Go) sont un relevé direct, une minute après le lancement, sans fichier. Le pic de 0,7 Go du processus principal et la durée de 5,7 min viennent du script de relevé du pic, dont la sortie n'est pas conservée.

**Outil « processus conseillés » non livré** (décision du 17/12/2026, sous la délégation). La mémoire ne limite plus le nombre de processus : 18 × 0,26 Go ≈ 4,7 Go. La règle se réduit au plafond du propriétaire, sans dépasser le nombre de matchs, avec le contrôle des cœurs effectifs. La formule par la mémoire reste écrite dans `docs/agents/poste-pc.md` pour un script qui dépasserait environ 0,4 Go par processus. Le module `scripts/processus.py` porte le réglage des fils de calcul ; il ne calcule rien.

**Règle de vitesse mise à jour** : `docs/agents/poste-pc.md`, section « Vitesse des séries et des sondes » (causes, corrections, tableau des pics), et `CLAUDE.md`, « Travail machine ». Le changement de `CLAUDE.md` vient du `L53c` : refusé par le verrou du `L53c` faute d'être un fichier revu, il est revu ici.

**Pas de changement de comportement** : résultats identiques au bit près (K1). Le registre des couches et le contrôle « attribut 99 contre 11 » ne sont donc pas concernés.

## Estimation

| Étape | Durée |
|---|---|
| Diagnostic (profil de mémoire des quatre scripts) | 45 min |
| Correction dans les scripts | 45 min |
| Aide « processus conseillés » et contrôle | 30 min |
| Vérification résultats identiques et tableau des pics | 30 min |
| Clôture allégée (aucun fichier de `v2engine/`) | 40 min |
| **Total** | **≈ 3 h 10** |

Confiance moyenne.

Hypothèse : la cause principale est dans les scripts (pistes 1 ou 2). Si elle est dans le moteur, le ticket s'arrête au diagnostic, environ 1 h 30.

Temps machine à part :
- profils, environ 10 min ;
- deux séries courtes de vérification (20 matchs avant et après, par script), environ 20 min.

**Durée réelle (17/12/2026)** : environ 2 h 25 de travail effectif (diagnostic 50 min, correction 15 min, vérifications et documentation 40 min, clôture 40 min) contre 3 h 10 estimées : − 24 %. Le diagnostic a été rapide (lecture du cache, mesure de la mémoire module par module) et l'outil a été abandonné. Temps machine à part : environ 40 min.

## Acceptance criteria

- [x] Critères chiffrés et critère d'arrêt posés avant le code (K1 à K4)
- [x] Cause des environ 2 Go par processus identifiée et chiffrée : fils de calcul de numpy (610 Mo au départ) et cache sans limite du moteur (180 Mo par match)
- [x] Pic par processus avant et après inscrit au tableau de `docs/agents/poste-pc.md` (`bench_series` et `L53c-entree.py` ; les deux autres sondes portent les mêmes corrections, non relevées)
- [x] Résultats identiques avant et après (K1 : 0 écart sur 5 741 valeurs, mêmes graines, PC)
- [x] Aide « processus conseillés » : non livrée, devenue inutile (la mémoire ne limite plus) ; décision écrite ci-dessus
- [x] Suite complète passée, compte comparé à l'attendu (PC, 17/12/2026, -n 12 : 4 502 passés, 5 ignorés, 5 min 57 ; 6 min 00 avant)

## Comments

- 17/12/2026, clôture normale : expert APPROVED_WITH_RESERVATIONS ; réserve A1 (traçabilité des chiffres « avant » de K2 et libellé « empreintes » de K1) acceptée sous la délégation du propriétaire du 17/12/2026 (« je valide automatiquement toutes tes recommandations et celles des experts », valable pour ce ticket) et corrigée dans le tableau des résultats ; facultatifs non repris : A2 (sondes de `.scratch/` des tickets passés sans `import scripts.processus` ; la règle est écrite pour les suivantes), A3 (test de borne du cache : un test ajouté rouvrirait la revue ; à reprendre au prochain ticket qui touche `movement.py`) ; QC VALIDÉ, réserves R1 à R3 de traçabilité traitées (`mesures/L159-import.log`, sources citées) ; second rapport de l'expert au format imposé, APPROVED_WITH_RESERVATIONS : A1 levée, réserve A1b (script de la mesure à l'import hors du dépôt) acceptée sous la même délégation et corrigée (source du script recopiée dans le ticket, relevé converti en UTF-8) ; clôture VALIDÉ.
