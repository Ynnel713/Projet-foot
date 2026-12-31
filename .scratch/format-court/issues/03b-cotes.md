# 03b: Jeu sur les côtés, passes appuyées, coup d'envoi

**Status:** implémenté (31/12/2026) — en attente de /valider-ticket-simulafoot

**Origine :** propriétaire, 31/12/2026 (DEC-375) : « Les chantiers prioritairez selon moi sont le pressing et le jeu latéral qui est quasi inexistant pour le moment » ; puis, après un match vu à l'écran : « jeu latéral encore trop absent », « passe molle », « Au coup d'envoi il est normal de jouer en retrait mais une courte passe. On voit rarement un long ballon en l'air vers sa défense ».

**Ce que voit le spectateur :** les passes sont appuyées et arrivent franches ; le porteur sert plus souvent l'ailier ou le latéral libre, d'où plus de centres ; au coup d'envoi, deux partenaires viennent près du ballon et le premier geste est une courte passe au sol en retrait.

**Classification :** systémique. **Critère d'arrêt :** ballon dans un couloir sous 28 % du temps ; grappes au-dessus de 19 % ; buts hors de 2,3 à 3,5 ; milieux ou buteurs reconnus moins de 85 % sur un match, ailiers moins de 72 % (D-153) ; attribut à l'envers.

**Dettes portées :** D-158 (buts), D-153 (ailiers), D-121 et D-142 (allégées), D-166 (coup d'envoi). Mesurées, non traitées : D-09, D-16, D-39 (couloir opposé : défenseur le plus loin du ballon à 8,0 m de l'axe, 8,7 au réel).

## Test de légitimité

(a) Types : `possession.IDEAL_ARRIVAL_MPS`, recalée sur le réel ; table de coupe, mesurée sur le moteur ; `decision.PRESSURE_KEEP_SHARE`, paramètre de loi, recalé sur le réel ; `restart.KICKOFF_SUPPORT_M` et `KICKOFF_PASS_M`, règle du métier (deux joueurs au ballon au coup d'envoi), provisoires. (b) Aucune part de passes vers les côtés n'est visée ni codée : elle découle de la gêne que chaque receveur subira. (c) Attributs : Pace et Acceleration des adversaires, par ce qu'ils courent pendant la passe ; aucun nouveau. (d) Suppression : sans la gêne à l'arrivée, 25 % du temps dans les couloirs ; sans la vitesse, 30 % mais des passes 17 % trop lentes.

## Ce que disent les vrais matchs (20 matchs SkillCorner, même lecteur ; `mesures/03b-reel.log`, `03b-vitesse-passes.log`)

- Nos couloirs sont occupés comme au réel (ballon à l'intérieur, un partenaire dans un couloir donné 80 contre 76 %, libre à 5 m 74 contre 73 %), mais le porteur de l'axe ne les sert que dans 9 à 12 % de ses passes, contre 31 %.
- Il voit ce partenaire (75 à 85 % des cas) et préfère une passe courte dans l'axe, qu'il croit sûre à 94 % : il lisait la gêne du receveur au départ du ballon, pas à son arrivée.
- Vitesse moyenne des passes au sol : 9,7 m/s à 10-15 m, 11,1 à 15-20, 12,0 à 20-25 au réel ; 8,0, 8,7 et 9,4 chez nous. En visant 8 m/s à l'arrivée au lieu de 6 : 10,1, 10,9 et 11,7.
- Ballon perdu dans les 5 s : 23 points de plus avec un adversaire à 3 m ou moins à la réception qu'à 12 m et plus (`L27a`) : poids de 0,26 à 0,37 selon la distance retenue dans cette tranche.
- Coup d'envoi : 8 sur 20 partaient en l'air, jusqu'à 38 m vers un central ; le partenaire le plus proche était à 17 m.

## Essais (48 à 96 matchs chacun, `mesures/03b-essais.log`)

- Voir 15 m plus loin ; couloirs aussi dangereux que l'axe dans la grille : 24 et 27 % : écartés.
- Passes à 9 m/s : 4,0 buts ; à 8 : 3,3 ; couloirs 25 %.
- Gêne à l'arrivée seule, poids 0,25 et 0,5 : couloirs 30 et 36 %, buts 2,5 et 1,7.
- Les deux, version codée, poids 0,27 et 0,35 : couloirs 30 %, buts 3,2 et 3,1, passes vers l'avant 30 et 27 % : 0,3 retenu.

- Même gêne pour la conduite que pour la passe (`la4`, poids 0,3) : couloirs 31 %, centres 13,0, buts 2,9 ; à moitié : 30 %, 12,3, 3,1. Retenue entière : sans elle, un central pressé et le gardien gardaient plus souvent le ballon au pied (deux tests du gardien prudent en échec).
- La chance de réussir que le porteur prête à sa passe datait de passes lentes : 93,6 % prévu, 95,5 % gardé, l'écart le plus grand de 16 à 32 m (`mesures/03b-coupes.log`). Table remesurée.

## Contenu

1. `possession.IDEAL_ARRIVAL_MPS` 6 → 8 m/s ; table de coupe `_CUT_*`, `UNFORESEEN_CUT` et `_MISS_NOT_LOST` remesurées sur le moteur, comme à chaque changement du ballon (`18g`, `18j`, `47`, `L38b`).
2. `decision.pressure_on_arrival` : la gêne du receveur d'une passe au sol est lue à l'arrivée du ballon, chaque adversaire rapproché de ce qu'il court d'ici là ; `PRESSURE_KEEP_SHARE` 0,5 → 0,3. La conduite est jugée par la même loi, là où et quand le porteur arrive.
3. `restart.kickoff` : les deux partenaires dont la place est la plus proche du centre viennent à 8 m derrière le ballon et 5 m de chaque côté ; première passe à 15 m au plus.

## Série finale `f38` : attendus et puissance, écrits avant lecture (31/12/2026)

- **Match d'ensemble**, 200 matchs et 192 autres : buts attendus 3,0 à ± 0,17 (2,52 avant) ; centres par équipe 6,5 (4,8) ; tacles 7 (10,5). La table de coupe n'a pas été essayée seule : son effet sur ces chiffres est inconnu.
- **Couloirs**, 96 matchs : 31 % à ± 1 (24 avant, 45 au réel) ; de l'axe vers un couloir 15 % (12).
- **Grappes** : 17 % à ± 1,2. **Reconnaissance**, 36 matchs par joueur : erreur type 5,4 à 6 points.

Une série `f37`, lancée avant la règle de la conduite et la table, a été annulée sans être lue.

## Résultat (série `f38` ; `mesures/FC3b-serie.log`, `f38-grappes.log`, `f38-couloirs.log`, `f38-identite.log`, `03b-imprudence.log`, `03b-coup-envoi.log`, `03b-buts.log`)

| | Avant (`03i`) | Livré | Réel |
|---|---|---|---|
| Ballon dans un couloir (96 matchs) | 24,0 % | 28,7 % | 44,9 % |
| Passes de l'axe vers un couloir (96) | 12 % | 15 % | 31 % |
| Cinq joueurs ou plus à 8 m du ballon (96) | 17,8 % | 11,1 % | 7,5 % |
| Partenaires libres devant (96) | 0,87 | 0,97 | 0,98 |
| Passe avec un adversaire à moins de 3 m (96) | 39 % | 30 % | 39 % |
| Buts par match (392) | 2,52 | 3,11 | objectif 2,7 à 3 |
| Centres par équipe (200) | 4,83 | 4,76 | |
| Corners par match (200) | 1,39 | 1,67 | |
| Tacles ; fautes par match (200) | 10,5 ; 7,3 | 7,9 ; 5,6 | 11,2 ; 7,0 par minute de jeu |
| Buts nés d'un dribble ; d'un centre | 25 ; 15 % | 18 ; 17 % | |
| Coups d'envoi en l'air | 8 sur 20 | 0 sur 19 | |

**Reconnu sur un match** (36 matchs par joueur) : milieux 90 %, buteurs 92 %, ailiers 76 % (95, 94 et 68 % au `03i` ; écarts non établis).

**Critères d'arrêt** : tous tenus (couloir 28,7 % pour 28 ; grappes 11,1 pour 19 ; buts 3,11 ; milieux 90, buteurs 92, ailiers 76 pour 72). La marge sur les couloirs est mince.

**Contre les attendus écrits** : buts 3,11 (3,0 ± 0,17) ; couloirs 28,7 % (31 ± 1 : **moins**) ; centres 4,8 (6,5 : **pas de hausse**) ; tacles 7,9 (7) ; grappes bien mieux qu'attendu (17 ± 1,2). La table de coupe, jamais essayée seule, est la seule différence avec les essais : en jugeant les passes plus sûres, elle rend aussi celles de l'axe plus tentantes.

**Ce qui se dégrade** : tacles et fautes (D-168) ; courses rapides des défenseurs centraux 135 → 120 m et des milieux défensifs 229 → 209 (200 matchs) ; le porteur est trop tranquille quand il passe (30 contre 39 %) ; le gardien touche plus de ballons (16,5 → 24 par match) et en joue 75 % hors de sa surface (71), mais au contact deux fois moins souvent.

**Limites** : une seule source réelle ; de l'axe vers l'aile, encore la moitié du réel : les longs ballons vers l'aile sont au `03d`.

**Anciens tickets** : `L48` (dédoublement), `L39` (centres variés), `L161` (renversements) : non traités, au `03d`.

## Contrôles

- `tests/test_v2engine_cotes.py` (14 tests) ; engagement et début de période dans `test_v2engine_ballon_mort` et `test_v2engine_mi_temps`. Vingt et une erreurs plantées dans le code, toutes vues.
- Tests recalés, aucun retiré : valeurs de précision, de dureté et de coupe (nouvelles lois) ; une scène de combinaison (Q un mètre plus loin pour rester la meilleure passe) ; deux scènes du contrôle « 99 contre 11 » ; un test de l'ancien moteur qui échouait selon le tirage (graine posée) ; la scène de la garde défensive (autre graine : sur 40 graines, la garde tient autant qu'avant) ; une frappe de loin reculée de 30 cm.
- **Un test relâché** : gardien prudent, 7 → 10 % de sorties balle au pied dans la scène ; accord du propriétaire, provisoire, à ramener sous 7 au `03h`.
- Contrôle complet (32 graines) : au dernier lot de l'étape 3 (DEC-374).

## Réponses du propriétaire (31/12/2026)

- Bilan (tacles, courses rapides) : « Oui, livrer (Recommandé) ».
- Gardien, 10 sur 100 dans la scène de test : « Oui, provisoirement (Recommandé) ».

## Estimation

Prévu 2 à 4 h. Réel : environ 5 h de travail, plus les attentes de séries.
