# L159: Mémoire des sondes et des séries (outillage, urgent)

**Status:** à faire ; **urgent** ; outillage hors moteur, hors de l'ordre des phases (`CLAUDE.md`, « Ordre unique des phases ») ; **prochain ticket**, juste après la clôture du `L53c` (pas pendant ses mesures : code figé ; décision du propriétaire du 17/12/2026 : « Ça doit être le prochain ticket ») ; créé le 17/12/2026 sur la demande du propriétaire, « Oui crée le en urgent », après les règles de vitesse des sondes (`docs/agents/poste-pc.md`, section « Vitesse des séries et des sondes »).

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

## Acceptance criteria

- [ ] Critères chiffrés et critère d'arrêt posés avant le code
- [ ] Cause des environ 2 Go par processus identifiée et chiffrée (scripts, sonde ou moteur)
- [ ] Pic par processus avant et après, pour chaque script, inscrit au tableau de `docs/agents/poste-pc.md`
- [ ] Résultats identiques avant et après (empreintes et json, mêmes graines, PC)
- [ ] Aide « processus conseillés » livrée et documentée dans la règle de vitesse
- [ ] Suite complète passée, compte comparé à l'attendu

## Comments
