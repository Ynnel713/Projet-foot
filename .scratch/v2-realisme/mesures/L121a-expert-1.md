Ticket : v2-realisme/L121a
Empreinte : 1ccd89665f8fab99620861fa6746c03d01ab7a88044c3f1843011bf3d1d482e6
Verdict : REJECTED
Résumé : L'outillage est solide (Holm, bandes, seuil absolu, appariement par graine, exceptions L117 et L119d conformes au contrat), mais la ligne 4 de la porte A (cibles à 10 m/s ou plus) divise des discontinuités des deux camps par le seul temps en défense : population incohérente entre numérateur et dénominateur, valeur gonflée et biais sur l'écart relatif lu contre la bande de 5 %.

## Identification
- Périmètre : `docs/agents/portes.md` (nouveau), `scripts/porte.py` (nouveau), `tests/test_porte.py` (nouveau), `scripts/sonde_bloc.py` (part des replacements urgents), `tests/test_sondes_bloc_relances.py`, `CLAUDE.md` (puce « Portes »). Aucun fichier de `v2engine/`, donc la classification « local (outillage) » est cohérente.
- Lu en appui : `scripts/bench_series.py` (`summary`, `p_value`, format JSON `matchs` / `par match`), `scripts/sonde_trace_sans_ballon.py` (clés `inv *`, `secondes`), `scripts/sonde_suivi_place.py`, `v2engine/defense.py:302-375` (`ThreatRead`, `retreat_urgent`), `v2engine/cerveau.py:563-585`, la référence `.scratch/v2-realisme/mesures/L119b-appariement.py`, le ticket parent L121 et la réserve A3 du L105.
- Tests : PC Windows, 4 424 passés, 5 ignorés (NLG). Ce compte est cohérent avec l'attendu (5 ignorés NLG).

## Analyse du réalisme
C'est un ticket d'outillage, sans effet dynamique sur le moteur. Le point à juger est la fidélité du tableau au contrat figé, parce que la porte A conditionne le démarrage du thème B. Une ligne mal définie fausse un verrou du projet sans toucher le football simulé.
- La sonde du bloc ne fait que lire `ball.threat_reads` avec `.get`, sans consommer de tirage aléatoire ni écrire quoi que ce soit. Le déterminisme est préservé.
- La part des replacements urgents comptés à chaque pas de cerveau est une part pondérée par le temps. C'est acceptable, mais à nommer ainsi.

## Vérifications
Tout a été vérifié par lecture du code. Je n'ai demandé aucune exécution.
- **Holm** (`porte.py:282-291`) : la descente est correcte (seuil alpha/(n−rang), arrêt au premier échec). La famille compte bien 25 tests : 16 lignes (1, 2, 3a, 3b, 4 à 14) plus 9 postes. Les 2 lignes « info » MC et MDC sont hors de la famille. C'est conforme à `portes.md:133`.
- **Verdicts** (`porte.py:315`) : rouge = Holm et mauvais côté ; alerte = p < 0,05 et mauvais côté. C'est conforme à `portes.md:102-103`.
- **Seuil absolu des buts sur second ballon** : `diff >= 0.05`, et le rouge exige en plus le rejet par Holm. C'est conforme à `portes.md:128`.
- **Exceptions** : MC et MDC sont lus contre `banc-l117`, et leur écart à `50b077c` est rapporté en info. Les figés sont lus contre `bloc-ref` (L119d), apparié par graine et dans la famille. Les deux sont conformes.
- **Appariement par graine**, des deux côtés :
  - banc : `doc["matchs"]` contient les graines (`bench_series.py:218`) ;
  - sondes : `m["match"]` (par exemple `sonde_bloc.py:254`) ;
  - les valeurs `None` sont filtrées (postes absents) ;
  - le test d'inversion d'ordre passe.
- **Lignes reprises du L119b** (1, 2, 3a, 3b, 5, 6, 7, charge AG et MOC) : leurs extracteurs sont identiques à ceux du L119b.
- **Ligne 4, fait observé** :
  - `_discontinuities` somme toutes les clés `inv discontinuités` qui finissent par `|10` (`porte.py:206-207`). Ces clés couvrent les deux camps, « défense » et « possession » hors porteur (`sonde_trace_sans_ballon.py:457-460` et `596-598`).
  - Elle divise par `m["secondes"]`, qui n'accumule que le temps du camp « défense » (`sonde_trace_sans_ballon.py:463-467`, `continue` avant `self.player_s += dt`).
  - Dans le vocabulaire du projet, « par joueur et par minute sans ballon » désigne `secondes`, c'est-à-dire le camp défense (L119b, sauts de cible). Les relevés antérieurs (L113, L114, L116 : 35,5 → 30,1 par minute pour défense|replacement) sont lus par camp et par rôle sur `inv temps`.
- **Ligne 4, conséquence (calcul posé)** : avec la formule actuelle, la valeur vaut (D_déf + D_pos) / T_déf. Son écart relatif apparié vaut environ ΔD/D − ΔT_déf/T_déf. T_déf dépend de la part de possession, qui peut bouger d'un ou deux points entre les révisions du thème A. Cela représente 20 à 40 % de la bande de 5 %, sans rapport avec les discontinuités. La valeur absolue est aussi gonflée (numérateur des deux camps), donc incomparable avec tous les chiffres cités jusqu'ici et avec la porte D qui la relira.
- **Part des replacements urgents** :
  - `args[0]` est bien le ballon (`match.py:2014`, appel positionnel).
  - `sprinting` est mis à jour pendant l'appel réel, avant la lecture.
  - En possession, `retreat_urgent` retire la lecture (`defense.py:347-349`), donc toutes les décisions de replacement avec ballon entrent au dénominateur comme « non urgentes ».

## Anomalies
A1 [BLOQUANT] — La ligne 4 de la porte A mélange deux populations.
- **Preuve** : le numérateur couvre les deux camps (`scripts/porte.py:206-207`), le dénominateur le seul temps en défense (`scripts/sonde_trace_sans_ballon.py:463-467`).
- **Conséquence** : sur une des 25 lignes qui décident la porte, la valeur est fausse et l'écart relatif biaisé par la part de possession. Il faut corriger maintenant, avant que la porte soit jouée (L121b) : après, il faudrait toucher une définition gelée.
- **Correctif** (une ligne), en suivant le vocabulaire du projet (« sans ballon » = camp défense, dénominateur `secondes`) : filtrer le numérateur sur les clés `défense|…|10`. L'autre option cohérente, tous camps divisés par `sum(m["inv temps"].values())`, s'éloigne de la définition des autres lignes et de `portes.md:119`. Je recommande la première.
- **Test de la correction** : dans `tests/test_porte.py`, un match de sonde synthétique avec des discontinuités `possession|replacement|10` non nulles et `défense|replacement|10` connues ; vérifier que la ligne 4 ne lit que la part défense divisée par `secondes`.

A2 [RÉSERVE] — La part des replacements jugés urgents compte les décisions prises en possession.
- **Preuve** : `scripts/sonde_bloc.py:105-108` filtre sur le seul rôle, alors que `defense.py:347-349` rend ces décisions non urgentes par construction.
- **Conséquence** : la mesure est diluée, et un changement de la part de possession la déplace. Elle est en lecture seule (`portes.md:145`), ce qui la rend moins sûre pour lire l'effet du L105, sans fausser de verdict.
- **Correctif** : ne compter que si `intention.situation` appartient aux situations sans ballon (comme `WITHOUT_BALL` dans la sonde des traces), et nommer la mesure « part du temps de décision ».
- **Test** : il reste `0 < urgentes < décisions`, plus une assertion que toutes les décisions comptées ont une situation sans ballon.

A3 [FACULTATIF] — Le dénominateur « décisions » compte des pas de cerveau, donc du temps, et non des décisions. Seul le libellé est en cause.

## Recommandation finale
Rejet, pour un défaut de définition démontré et localisé, simple à corriger (A1). Le reste de l'outillage est correct et fidèle au contrat validé par le propriétaire.

Avant de représenter le ticket :
- corriger A1 et ajouter son test ;
- de préférence, corriger A2 dans le même passage, puisque la sonde sera rejouée au L121b pour la comparaison avant / après.

À surveiller au L121b :
- l'essai à blanc de la ligne 4 est à refaire après la correction ;
- la course rapide des DC à + 5,8 % (constat du développeur, lu après le gel du contrat) est à rejouer sur les graines 100 à 199, comme prévu ;
- la part des replacements urgents « avant » (`16bdc2d`) demande de passer la sonde modifiée sur cette révision dans un worktree.

Fichiers clés :
- C:\simulafoot\scripts\porte.py
- C:\simulafoot\scripts\sonde_trace_sans_ballon.py
- C:\simulafoot\scripts\sonde_bloc.py
- C:\simulafoot\docs\agents\portes.md
