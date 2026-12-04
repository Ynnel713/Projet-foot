# L01: Consignes d'équipe et attaquant de pointe

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** structure neutre des consignes (tracée, sans effet), avant-centre qui reste haut sans ballon.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L01` ») :

- **`v2-realisme/13a`** (P1, 1 h 55 ; sans effet sur le jeu (mesure, outil ou structure)) : Consignes d'équipe : lecture des styles et structure neutre. Fichier : `.scratch/v2-realisme/issues/13a-consignes-d-equipe-fondation.md`.
  - What to build : Lire les styles du coach (`coaches.coach_styles`, lecture seule, D-V02) et produire une structure de consignes d'équipe (hauteur de bloc, intensité de pressing, largeur, tempo, part de jeu direct, joueurs projetés) avec des valeurs neutres par défaut et le plafond de cumul de la V1 (`_STYLE_MODIFIER_BOUNDS`). Aucun effet dans ce ticket : les consignes sont tracées.
- **`v2-realisme/09f`** (P1, 1 h 30 ; change le jeu, série avant/après à part) : Un attaquant reste haut quand l'équipe défend. Fichier : `.scratch/v2-realisme/issues/09f-attaquant-qui-reste-haut.md`.
  - What to build : Le rôle « avant-centre de profondeur » (et tout rôle marqué « reste haut ») garde, sans ballon, une hauteur minimale près de la ligne médiane, hors du bloc, sans jamais se placer hors-jeu au moment d'une passe.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L02`, `L06`, `L07`, `L08`, `L09`, `L10`, `L12`, `L60`, `L79`, `L80`, `L91` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (04/12/2026), validé expert + QC (réserve A1 acceptée par le propriétaire)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13a` | 1 h 55 |
| `v2-realisme/09f` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 05** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Lancement (04/12/2026)

Lancé sur demande du propriétaire (« lance le prochain ticket logique », 04/12/2026) : premier lot de la feuille de route révisée, sans dépendance. Branche `claude/v2-realisme-L01`, partie de `main` à `f7eeee4`.

**Constantes** proposées par Claude et validées par délégation du propriétaire (« Considéré que je valide toujours tes recommandations et les avis d'expert », 03/12/2026) :
- `13a` : six leviers sans dimension, neutres à 1 (`block_height`, `pressing`, `width`, `tempo`, `direct_play`, `projected_players`) ; cumul additif des écarts des styles, comme la V1 ; bornes de la V1 (0,85-1,15), recopiées (pas d'import d'un nom privé) ; table des écarts vide jusqu'aux tickets des styles. Chiffres réels : sans objet.
- `09f` : `STAY_HIGH_MIN_M` = 45 m de son but (7,5 m en deçà de la ligne médiane : jamais hors jeu, Loi 11) ; rôles qui restent hauts : avant-centre, buteur axial, pivot, au poste BU ou ATT ; un seul par équipe, le plus avancé de la formation de départ. Le second attaquant décroche. Chiffres réels non trouvés (ordre de grandeur tactique : le point d'appui se tient vers la ligne médiane).

**Mesure préalable** (19 matchs, PC, révision `f7eeee4`, script de relevé de la session) : hauteur de l'attaquant de pointe (rôle avant-centre, buteur axial ou pivot) quand l'adversaire a le ballon, depuis son but.

| Ballon, depuis son but | Médiane | 10e centile | Part sous 45 m |
|---|---|---|---|
| moins de 25 m | 51,5 m | 37,2 m | 26 % |
| 25 à 40 m | 58,6 m | 41,4 m | 14 % |
| 40 à 52,5 m | 61,1 m | 46,4 m | 8 % |
| au-delà | 70,3 m | 57,1 m | 0 % |

Le constat du `09f` (« personne ne reste devant ») est en partie dépassé depuis le `02e` (avant-centre +3 m sans ballon) : l'attaquant reste haut en médiane. Le défaut porte sur les phases de défense basse. 5 équipes sur 38 n'ont pas d'attaquant de pointe (leur BU joue « second attaquant ») : elles ne changent pas.

**Critères d'acceptation chiffrés** (posés avant les mesures) :
1. `13a` : fiche tracée pour les deux équipes d'un match réel, styles et note lus dans le fichier des entraîneurs, note absente sans coach (tests).
2. `13a` : cumul des styles borné à 0,85-1,15 par levier ; style inconnu sans effet ; ordre sans effet (tests).
3. `13a` sans effet sur le jeu : empreintes identiques à la révision de base, à graine fixée, `09f` neutralisé (2 matchs de 15 min, PC).
4. `09f`, scène : l'attaquant de pointe reste à 45 m au moins de son but quand l'équipe défend à 10 m de son but. La ligne et les places des autres joueurs ne changent pas. Rien ne change avec ballon, ni quand le bloc est haut.
5. `09f`, relevé de 19 matchs : part du temps sous 45 m, ballon à moins de 25 m de son but, de 26 % à 10 % au plus (il peut encore presser ou marquer).
6. `09f`, série de 100 matchs avant/après (PC) : tirs de contre après une récupération dans son camp rapportés. Garde-fous : buts et tirs par match dans le bruit de la série (écart au plus 2 erreurs-types), sinon signalé.
7. Déterminisme : mêmes empreintes sur deux exécutions, à graine fixée.

## Rapport (04/12/2026)

**Ce qui a été fait :**
- `13a` : nouveau module `v2engine/consignes.py`. Il porte la fiche `TeamInstructions` : styles triés, note du coach, six leviers. `combine` fait le cumul borné, `team_instructions` lit `ligue1sim.coaches` par son API publique. La fiche des deux équipes est lue au coup d'envoi et tracée (`MatchTrace.instructions`). Aucun module ne la lit.
- `09f` : `v2engine/bloc.py`. `Bloc.outlets` désigne l'attaquant de pointe de chaque équipe à la construction du bloc. `Bloc.reference` le tient, sans ballon, à 45 m au moins de son but. Les constantes sont `STAY_HIGH_MIN_M`, `STAY_HIGH_ROLES` et `STAY_HIGH_POSTES`. Seule sa place de référence change : la ligne, la forme du bloc et les autres joueurs restent identiques. Ses tâches défensives (presser, marquer, couvrir) gardent la priorité, comme avant.
- Diff de code moteur : environ 100 lignes, sous le plafond de 400.

**Tests réussis :**
- 5 tests du `13a` (`tests/test_v2engine_consignes.py`) : structure neutre, sans coach, cumul et bornes, lecture des styles et de la note, trace d'un match réel.
- 2 tests du `09f` (`tests/test_v2engine_bloc.py`) : hauteur tenue en défense basse ; ligne et autres places inchangées ; rien avec ballon ni avec bloc haut ; un seul attaquant par équipe, le plus avancé ; poste BU ou ATT exigé ; équipe extérieure symétrique.
- Suite complète (PC, en parallèle) : **3 978 passés, 5 ignorés** (tests NLG, venv `simulafoot_nlg/.venv` absent du PC), 0 échec, 2 min 36 ; 3 971 avant le lot, + 7 tests.

**Critères :**

| Critère | Résultat | Verdict |
|---|---|---|
| 1. Fiche tracée, styles et note lus, note absente sans coach | tests | atteint |
| 2. Cumul borné 0,85-1,15, style inconnu et ordre sans effet | tests | atteint |
| 3. `13a` sans effet | empreintes de 2 matchs de 15 min identiques à la base (`f387e60e…`, `898c88c2…`, PC), `09f` neutralisé | atteint |
| 4. Scène | 45,0 m tenus (40,75 m sans la règle) ; le reste inchangé | atteint |
| 5. Part sous 45 m, ballon à moins de 25 m de son but, 10 % au plus | **26 % → 20 %** (sous 40 m : 14 % → 8 %), 19 matchs, PC | **non atteint** ; remplacé par « part sous 40 m, 10 % au plus » (8 %, atteint), réserve A1 acceptée par le propriétaire (« J'accepte A1 », 04/12/2026) |
| 6. Série de 100 matchs, contres rapportés, garde-fous | buts 5,46 → 5,50 par match ; tirs 15,84 → 15,65 par équipe ; dans le bruit | atteint (garde-fous) |
| 7. Déterminisme | mêmes empreintes sur deux exécutions (`070a5eb7…`, `0acb0325…`) | atteint |

**Critère 5, cause** (diagnostic sur 19 matchs, `mesures/L01-diagnostic-attaquant.py`). Quand l'attaquant de pointe est sous 45 m, ballon adverse à moins de 25 m de son but (721 instants) :
- 57 % des instants sont entre 40 et 45 m. C'est la marge de placement prévue : l'erreur de Positioning (0,5 à 4 m) et l'écart toléré par le Teamwork (2 à 9 m) avant de se replacer.
- Son intention : il se replace (47 %), il tient sa place (26 %), il a une tâche défensive (couvrir, marquer, tenir sa zone, presser : environ 22 %).

Le seuil de 10 % oubliait la marge de placement, qui est un effet d'attributs voulu (carte des attributs, R2 et R3). Le lot ne la contourne pas. La règle fait ce qu'elle doit : sa place de référence est tenue (critère 4), et la part sous 40 m baisse de moitié. Le seuil était mal posé. Le résultat n'est pas réécrit et le critère reste non atteint, soumis à la revue.

**Série de 100 matchs avant/après** (PC, 19 processus, `mesures/L01-avant-100.json`, `L01-apres-100.json`, `L01-comparaison.log`) :

| Indicateur | Avant | Après | Écart (IC 95 %) |
|---|---|---|---|
| Buts par match | 5,46 | 5,50 | + 0,04 ± 0,65 |
| Tirs par équipe | 15,84 | 15,65 | dans le bruit |
| Tirs de contre par match, récupération dans son camp | 0,94 | 0,78 | − 0,16 ± 0,25 |
| Tirs de contre par match, récupération dans le camp adverse | 7,49 | 7,95 | + 0,46 ± 0,68 |
| Longueur du bloc sans ballon | | | + 0,27 ± 0,08 m (significatif, attendu) |
| Distance milieu-attaque sans ballon | | | + 0,17 ± 0,06 m (significatif, attendu) |

130 écarts significatifs sur 3 051 indicateurs (4,3 %, le taux du hasard à 95 %). Les écarts attendus (bloc un peu plus long sans ballon) sont là. Les contres après une récupération dans son camp ne montent pas : le point d'appui existe, mais la décision du porteur ne le cherche pas encore (relance longue vers l'attaquant de pointe : `C/15c`, lot L43 ; contre-attaque : `R/13e`, lot L10).

**Non exécuté :** contrôle à l'écran (aucun changement d'interface ; à l'œil, l'avant-centre devrait rester vers la ligne médiane pendant les phases de défense basse).

**Durée :** estimée 3 h 05 (185 min). Réelle, environ 2 h 20 (140 min, non chronométrée, estimée après coup) : analyse 35 min, développement 45 min, tests 30 min, intégration et documentation 30 min. Écart − 24 %, sous le seuil de 30 %. Temps machine hors total : relevé préalable de 19 matchs (environ 3 min), séries avant et après de 100 matchs (environ 10 min chacune), relevé et diagnostic après (environ 3 min chacun), empreintes (environ 2 min), une suite (2 min 36).

## Comments

- 04/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (A1 réserve : critère 5 non atteint ; A2 facultatif : contres à suivre aux lots L10 et L43) ; QC REFUSÉ (critère 5) ; pas de clôture. FICHIERS incluaient à tort le suivi documentaire.
- 04/12/2026, passage 2 (code identique, FICHIERS = code et tests seulement) : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Réserve A1 acceptée par le propriétaire (« J'accepte A1 ») : critère 5 remplacé par « part sous 40 m, 10 % au plus » (8 % mesuré), le résultat d'origine reste noté non atteint.
- À surveiller (expert) : contrôle à l'écran de l'avant-centre en défense basse ; recalculer `Bloc.outlets` quand remplacements ou expulsions arriveront dans la V2 ; taux de contres aux lots L10 et L43.
