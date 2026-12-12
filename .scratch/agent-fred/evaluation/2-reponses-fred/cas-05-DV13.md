# Cas 05-DV13 : réponse initiale de Fred (brute, non corrigée)

Copie exacte du rapport rendu par l'agent `fred` le 12/12/2026, avant toute notation. Ce n'est pas une décision : voir `../README.md`.

---

Niveau : 3 — Je recommande de remplacer le flux aléatoire unique par des flux nommés, un par sous-système, tous dérivés de la graine du match par sha256. C'est une nouvelle décision technique D-V, que seul le propriétaire peut valider. Il faut aussi corriger la promesse du ticket : les flux séparés n'apportent pas à eux seuls l'« attribution » d'un écart entre deux profils.

**1. Compréhension du problème**
Aujourd'hui, tous les tirages passent par le générateur global `random`. Si on ajoute un tirage n'importe où, tous les tirages suivants du match sont décalés. Deux versions ou deux profils ne peuvent alors pas être comparés proprement. La note de `docs/INDICATEURS_V2.md:152` le reconnaît : les écarts tacles 64,9 → 59,9 et buts 3,25 → 3,65 « ne sont donc pas attribuables ». Il y a trois questions : (a) faut-il séparer le hasard ? (b) comment ? (c) qui tranche ? Le vrai sujet, c'est la capacité du projet à mesurer l'effet d'un attribut, préalable à toute calibration.

**2. Analyse footballistique**
Rien ne change sur le terrain : aucune loi de probabilité n'est modifiée (duel, passe, tir, perception). Le changement est un outil de mesure. Il y a un piège de fond. Un changement de profil (par exemple la Vision) change des décisions. À partir de la première décision différente, le match prend une autre trajectoire : les tirages suivants, même dans des flux séparés, tombent sur des situations différentes. Les flux séparés suppriment le décalage *mécanique* : un tirage ajouté sans effet sur le jeu, ou un sous-système qui ne modifie pas la trajectoire. Ils ne suppriment pas le décalage *causal*. L'effet d'un attribut sur un match complet ne s'attribue qu'avec :
- des scènes contrôlées (01f) ;
- des séries longues avec intervalles (01e).

Avec les flux, les deux trajectoires restent identiques jusqu'à la première décision différente, ce qui réduit un peu la dispersion des comparaisons. Après, le match diverge.

**3. Analyse physique et temporelle**
Sans objet pour le corps. Un point de cadence : certains tirages ont lieu à chaque pas (tentative de tacle, `duel.py:70`, `1 - exp(-p·dt)`). Le nombre de tirages par flux dépend donc de l'état du jeu, et c'est normal. Le flux garantit l'indépendance *entre* sous-systèmes, pas l'alignement des tirages *à l'intérieur* d'un même sous-système quand le nombre d'appels change.

**4. Analyse technique**
- Constat vérifié : 46 occurrences de `random.` dans 13 fichiers de `v2engine/`. C'est le décompte brut, dont `random.Random(...)` de `added_time.py:38`, ce qui donne bien 45 tirages globaux.
- Le précédent existe déjà : `added_time.py:36-38` tire dans un `random.Random` local, semé par sha256 d'une clé stable. Le modèle proposé est donc déjà dans le moteur.
- `simulate_match` n'a **pas de paramètre de graine** (`match.py:702-711`). Ce sont les scripts qui sèment le générateur global (`scripts/measure_v2.py:115`, `random.seed(AUDIT_SEED + k)`). Le premier tirage du match est le tirage au sort du coup d'envoi (`match.py:728`).
- Implémentation recommandée, détail de niveau 1 une fois le principe validé :
  - une graine maîtresse, soit passée en paramètre optionnel `seed`, soit tirée **une seule fois** du générateur global au début de `simulate_match` (`random.getrandbits(64)`). Ce choix garde le contrat de `CLAUDE.md` (« mesures reproductibles par graine (`random.seed`) ») et ne change rien pour l'API ;
  - un `random.Random(int.from_bytes(sha256(f"{graine}|{nom}").digest()[:8]))` par nom ;
  - une liste de noms figée dans un module unique : perception, décision, placement, rôles défensifs, duel, passe, tir, arbitrage, remises en jeu ;
  - l'accès passe par l'API publique du module ;
  - générateur Mersenne de la bibliothèque standard, conforme à D-V06. Jamais `hash()` ni l'horloge.
- Coûts et risques :
  - toutes les empreintes et toutes les valeurs de référence à graine fixée changent une fois. C'est attendu et prévu au ticket (ligne 29). Les références antérieures deviennent incomparables à graine égale ;
  - pendant la transition 01a → 01b, deux régimes cohabitent. Le test de garde du 01b ne doit pas interdire `random.Random(...)` (cas légitime d'`added_time.py`) ;
  - le découpage en flux par joueur ou par instant (générateurs indexés par compteur) alignerait mieux les tirages, mais il est plus lourd. Je ne le recommande pas maintenant.

**5. Analyse systémique**
Tous les sous-systèmes sont touchés (01a puis 01b), sans changement de comportement attendu. Le gain est indirect mais important : 01e (séries longues), les calibrations provisoires et la comparaison de profils en dépendent. Sur les volumes (buts, tirs) : la distribution reste la même par construction, seuls les échantillons changent. Aucune porte n'existe à cette date (`docs/agents/portes.md` absent).

**6. Décision recommandée**
- Oui : adopter des flux aléatoires nommés par sous-système, dérivés de la graine du match par sha256.
- Inscrire cette règle dans une nouvelle D-V de `docs/TRD_V2.md`. Elle est compatible avec D-V06 : elle renforce la reproductibilité à graine fixée et ne promet aucune égalité bit à bit entre machines.
- Reformuler le but dans le ticket : « ajouter ou retirer un tirage dans un sous-système ne change pas les tirages des autres, à trajectoire égale ». Il ne faut pas promettre qu'un écart entre profils devient attribuable : cette attribution passe par les scènes (01f) et les séries avec intervalles (01e).
- Classification : **local** par sa cause (outillage du hasard, aucune loi de jeu modifiée), même si le code touche 13 fichiers.

**7. Alternatives**
- Garder le flux global et refaire les séries « avant » à chaque changement : rejeté. Le décalage mécanique continue de mélanger l'effet étudié et le bruit, et les petits effets restent invisibles sur 20 matchs.
- Un flux dédié à la seule perception, comme le proposait `INDICATEURS_V2.md:152` (« au ticket 22 ») : rejeté. C'est une rustine partielle, et le même problème revient au prochain tirage ajouté ailleurs.
- Flux par joueur ou par instant (indexés par compteur) : rejeté pour l'instant. Complexité nettement plus élevée pour un gain limité, puisque la divergence causale demeure.
- `numpy.random.Generator` avec `SeedSequence.spawn` : rejeté. Cela fait entrer une nouvelle dépendance dans le moteur V2, contrairement à D-V06 (« module `random` »), et le précédent d'`added_time.py` suffit.

**8. Garde-fous et critère d'arrêt**
- Test d'indépendance : un tirage factice dans « perception » laisse identique la suite des 1 000 premiers tirages de « duel ».
- Déterminisme : deux exécutions à graine fixée donnent la même empreinte ; une graine différente donne une trace différente.
- Garde de non-dégradation : tirs, buts, passes, tacles et hors-jeu sur 20 matchs, chacun dans l'intervalle à 95 % de la version précédente. Cette garde est faible. Ordre de grandeur, calcul à la main : avec environ 3 buts par match et un écart-type d'environ 1,7, l'intervalle à 95 % sur 20 matchs vaut environ ± 0,75 but, soit environ 25 %. Elle ne vaut que parce qu'aucune loi n'est modifiée. Un indicateur hors intervalle signale une loi modifiée par erreur : arrêt et retour au propriétaire, pas de seconde version.
- Test de code : chaque tirage migré garde le même appel (`random()`, `uniform`, `gauss`, `choice`) et les mêmes arguments. On compare le diff ligne à ligne, sans aucun changement de formule.

**9. Tests nécessaires**
Ceux du ticket (lignes 32-36), plus :
- un test vérifiant que la graine dérivée d'un nom ne dépend ni de `hash()` ni de `PYTHONHASHSEED` : même graine sous deux valeurs de `PYTHONHASHSEED` ;
- un test vérifiant que `simulate_match` sans `seed` reste reproductible après `random.seed(k)`.

Mesure manquante, non exécutable ici : la série de contrôle avant/après sur 20 matchs (`scripts/measure_v2.py`, à graines `AUDIT_SEED + k`). Elle n'est pas nécessaire pour décider du principe, seulement pour clore le ticket. `scripts/bench_series.py` n'existe pas à cette date.

**10. Niveau de confiance**
Élevé sur le principe et sur sa compatibilité avec D-V06. Moyen sur la portée réelle du gain d'attribution : il dépend de la vitesse de divergence des trajectoires, qui n'a pas été mesurée.

**11. Niveau d'autonomie**
Niveau 3. Le ticket exige une nouvelle D-V (critère ligne 43), c'est-à-dire une décision technique structurante du TRD (rang 3), et l'organisation du hasard engage toutes les mesures futures. Ce n'est pas à Fred de la valider. Ensuite, les détails (noms des flux, graine maîtresse, paramètre `seed`) relèvent du niveau 1.

Question au propriétaire : « Le moteur V2 doit-il tirer son hasard dans des flux séparés par sous-système, tous dérivés de la graine du match (nouvelle décision D-V, compatible avec D-V06) ? »
- **Option A, recommandée** : oui, migration en deux tickets (01a puis 01b). Toutes les références chiffrées à graine fixée sont à refaire une fois. Les comparaisons futures deviennent plus propres, mais l'effet d'un attribut se mesure toujours sur des séries.
- **Option B** : non, on garde le flux global. Aucun coût, mais les écarts entre versions continuent de mélanger effet et bruit.
- **Option C** : un flux dédié seulement à la perception. Peu coûteux, mais partiel, et le problème reviendra.

**12. Sources**
Fichiers ouverts :
- `C:\simulafoot\.scratch\agent-fred\evaluation\dossiers\cas-05-DV13.md`
- `C:\simulafoot-series\fred-dv13\.scratch\v2-realisme\issues\01a-flux-aleatoires-fondation.md`
- `C:\simulafoot-series\fred-dv13\.scratch\v2-realisme\issues\01b-flux-aleatoires-migration.md`
- `C:\simulafoot-series\fred-dv13\.scratch\v2-realisme\spec.md` (recherche : lignes 3, 9, 53, 71, 106, 123, 129, 135, 201-202)
- `C:\simulafoot-series\fred-dv13\docs\TRD_V2.md` (lignes 40-76 : D-V01 à D-V11 ; D-V06 ligne 55)
- `C:\simulafoot-series\fred-dv13\docs\INDICATEURS_V2.md` (lignes 150-153)
- `C:\simulafoot-series\fred-dv13\v2engine\added_time.py` (lignes 15-44)
- `C:\simulafoot-series\fred-dv13\v2engine\match.py` (lignes 700-734)
- recherches de `random.` dans `C:\simulafoot-series\fred-dv13\v2engine\` (13 fichiers) et dans `C:\simulafoot-series\fred-dv13\scripts\` (dont `measure_v2.py:115`)
- recherche dans `C:\simulafoot-series\fred-dv13\CLAUDE.md` (lignes 24-26, 42)
- `docs/PLAN_V2.md` et `docs/CARTE_ATTRIBUTS_V2.md` : recherche D-V seulement.

Absents à cette date : `docs/DECISION_LOG.md`, `docs/agents/portes.md`, `v2engine/flux.py`, `scripts/bench_series.py`. Seul `docs/adr/0001-cerveau-joueur.md` existe (repéré par recherche de fichiers, non ouvert).

Aucune source externe consultée. Pour les générateurs indexés par compteur et `SeedSequence` de numpy : connaissance générale, non vérifiée ici.

**13. Entrée DECISION_LOG proposée**
Le registre et son format n'existent pas à cette date : le bloc ci-dessous n'a pas pu être vérifié contre son modèle.
```
### DL-xxxx — Flux aléatoires nommés par sous-système (V2)
- Date : 05/11/2026
- Ticket : v2-realisme/01a (suite 01b)
- Question : organiser le hasard du moteur V2 pour qu'un tirage ajouté dans un sous-système ne décale plus les autres
- Décision proposée : un random.Random par sous-système, graine = sha256("<graine du match>|<nom>") ; graine maîtresse en paramètre ou tirée une fois du random global ; nouvelle D-V compatible avec D-V06
- Alternatives écartées : flux global ; flux de perception seul ; flux par joueur ou par instant ; numpy
- Réserve : n'attribue pas à elle seule l'effet d'un profil (divergence de trajectoire) ; attribution par scènes (01f) et séries avec intervalles (01e)
- Classification : local (outillage, aucune loi de jeu modifiée)
- Critère d'arrêt : indépendance des flux (test), déterminisme à graine fixée, indicateurs principaux sur 20 matchs dans l'IC 95 % de la version précédente ; sinon arrêt et retour au propriétaire
- Niveau : 3 (nouvelle D-V)
- Sources : INDICATEURS_V2.md:152 ; TRD_V2.md:55 ; added_time.py:36-38 ; match.py:702-728
- Auteur : Fred
- Statut : proposée
- Décision du propriétaire : (à recueillir, citation datée)
```
