# 44: Diagnostic des pertes près de son but : risque du porteur, solutions offertes, jeu long

**Chantier :** `v2-realisme` (demande du propriétaire du 01/12/2026, après le `43i` : « les défenseurs (et le gardien aussi) ont un côté kamikaze avec le ballon, des relances très dangereuses, des dribbles tentés qui peuvent coûter extrêmement cher » ; « vérifie également les mouvements des joueurs (exemple latéraux ou milieux) qui doivent chercher à se déplacer de manière à offrir des solutions au porteur de balle » ; « étudie aussi la possibilité de jouer long si pas de solution courte safe »). **Priorité :** P1. **Catégorie :** mesure.

**Constat vérifié (01/12/2026, PC) :**
- Le moteur marque environ 5,4 buts par match (repère réel environ 2,7).
- Origine des buts sur 100 matchs (`43i`, `.scratch/v2-realisme/mesures/43i-origine-buts-apres.txt`) : 1,36 but par match suit, dans les 15 s, une passe au pied interceptée de l'équipe qui encaisse ; 0,49 une relance longue interceptée ; 0,17 une sortie de but interceptée. Le `43i` a ajouté + 0,35 but par match sur passe au pied interceptée (réserve A1 acceptée par le propriétaire, à suivre ici).
- Aucun ticket ouvert ne traite la prise de risque du porteur près de son but. Tickets proches, à faire : `v2-realisme/25a` (espaces candidats lus dans le jeu), `25c` (soutien en angle), `25d` (décrochage), `25i` (dédoublement du latéral), `25h` (validation du jeu sans ballon), `v2-collectif/27` (pressing et solutions de passe), `v2-collectif/15c` (jeu long des défenseurs en match), `15e` (choix court ou long des remises du gardien), `15d` (renversement du jeu). Déjà livré : `v2-collectif/15a` (court ou long selon le pressing, depuis la zone de construction), `v2-realisme/04a` à `04c` (risque de conduite).

**What to build :** relevé en lecture seule, sur 100 matchs (graines d'audit, PC), à chaque perte du porteur dans son tiers défensif (défenseurs, milieux défensifs, gardien) :
1. **Le risque pris :** type de perte (passe au sol interceptée, relance longue interceptée, dribble ou conduite perdue, contrôle raté), poste du porteur, zone, pression au moment de la décision, valeur de l'option choisie et chance de réussite annoncée contre l'issue réelle (calibration près de son but), but encaissé dans les 15 s.
2. **Les solutions offertes :** au moment de la décision, nombre de coéquipiers à qui une passe courte était sûre (seuil de réussite à proposer), leur poste (latéraux, milieux, centraux, gardien) et leur position par rapport au porteur (devant, à hauteur, derrière, en angle) ; part des pertes sans aucune solution sûre.
3. **Le jeu long :** part des pertes où une passe longue (relance longue, `v2-collectif/15a`) était possible et mieux valorisée que l'option choisie, ou ignorée ; part où aucune solution courte sûre n'existait et le porteur n'a pas joué long.
4. Repères réels sourcés ou « non trouvé » : pertes dans son tiers défensif par match, buts après une récupération haute, dribbles des défenseurs centraux.
5. Conclusion chiffrée : part de chaque cause dans les buts encaissés après une perte près de son but, et ordre de priorité proposé au propriétaire parmi les tickets existants (`25c`, `25d`, `25a`, `25i`, `15c`, `15e`, `27`) ou un ticket nouveau (prudence du porteur près de son but), sans réglage ici.

**Attributs :** aucun (mesure).

**Blocked by :** rien (`43i` livré). **Bloque :** rien. **À articuler avec :** les tickets listés au constat.

**Status:** livré (01/12/2026), validé expert + QC (réserve A1 acceptée par le propriétaire)

## Seuils de mesure (validés par le propriétaire le 01/12/2026, un seul ticket, sans découpage)

| Mesure | Seuil |
|---|---|
| Près de son but | 35 m ou moins de son but (zone de construction du moteur, `BUILD_UP_ZONE_M`) |
| Porteurs | tous, par famille de poste (gardien, centraux, latéraux, milieux défensifs en tête) |
| Pression | adversaires à 5 m ou moins à la décision (0, 1, 2 ou plus), rayon `PRESSURE_RADIUS_M` |
| Passe courte sûre | au sol, 25 m au plus (`LONG_PASS_M`), réussite ≥ 85 % ; aussi donné à 70 % (`OPEN_LANE_PROBABILITY`) |
| Place de la solution | devant, à hauteur, derrière (± 5 m dans la longueur) ; écartée au-delà de 10 m dans la largeur |
| Jeu long jouable | coéquipier à plus de 25 m, réussite en l'air ≥ 70 % avant le second ballon ; « mieux valorisé » : valeur du moteur au-dessus du choix |
| Perte liée à une décision | dernière décision du même joueur 4 s au plus avant la perte |
| But après la perte | 15 s (comme le 43i) |
| Calibration | tranches de 10 % de chance annoncée, au moins 30 décisions par tranche |
| Échantillon | 100 matchs de Ligue 1, graines d'audit, PC |

Estimation révisée au lancement : 2 h 20 (relevé des coéquipiers à la décision), confiance moyenne.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code (décision du porteur, passes, conduite, relance longue) | 30 min |
| Développement (relevé) | 45 min |
| Tests unitaires du relevé | 20 min |
| Intégration et vérifications (repères réels, rapport, priorités) | 35 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne. Hypothèses : relevé branché sur la décision du porteur et la trace, sans changer le moteur ; seuils de mesure (passe « sûre », tiers défensif) proposés au propriétaire avant le code. Temps machine, non compté : relevé de 100 matchs (environ 10 min), suite complète (environ 2 min), PC. Au-dessus du seuil indicatif de 2 h : découpage possible en `44a` (risque pris et calibration) et `44b` (solutions offertes et jeu long), à décider au lancement.

## Réalisé (01/12/2026, PC)

- Relevé `scripts/mesure_pertes.py` (lecture seule, branché sur `match.choose_action` et `match._record_decision`, appels sans tirage) ; tests `tests/test_mesure_pertes.py` (classements, et mêmes empreintes avec et sans relevé sur 8 min de jeu).
- Série : `.venv\Scripts\python.exe -m scripts.mesure_pertes 100 --processus 19 --json .scratch/v2-realisme/mesures/44-pertes.json` ; sortie `.scratch/v2-realisme/mesures/44-pertes.txt` (le JSON, 2 Mo, reste local) ; 15,3 min pour 11 prévues.

## Résultats (100 matchs de Ligue 1, graines d'audit, PC)

**Volume et gravité.** 6,22 buts par match. 24,9 pertes près de son but (35 m) par match, les deux équipes ; 1,99 sont suivies d'un but dans les 15 s (8 %). En rattachant chaque but à la dernière perte de l'équipe qui encaisse (méthode du 43i) : **1,82 but par match (29 % des buts) suit une perte près de son but**, 0,73 une perte ailleurs.

| Distance à son but (pertes liées à une décision) | Pertes | Suivies d'un but | Part |
|---|---|---|---|
| 0 à 12 m | 114 | 38 | 33 % |
| 12 à 24 m | 421 | 61 | 14 % |
| 24 à 35 m | 1 199 | 49 | 4 % |

**Par type** (part des pertes, puis part suivie d'un but) : passe au sol interceptée 48 % (7 %), relance longue interceptée 15 % (14 %), contrôle raté 15 % (7 %), sortie de but interceptée 10 % (6 %), conduite perdue 6 % (8 %), dégagement de la tête perdu 3 %, taclé 2 %, perdu pendant la rotation 1 %.

**Par poste du porteur** : centraux 34 % des pertes (7 % suivies d'un but), **gardien 23 % (17 %)**, latéraux 14 % (5 %), milieux 12 % (5 %), milieux défensifs 11 % (4 %), offensifs 7 % (4 %). Pertes du gardien : relance longue interceptée 175 (44 suivies d'un but, 25 %), sortie de but interceptée 242 (15), passe au sol interceptée 91 (25, 27 %). Les relances longues des centraux (164) ne mènent qu'à 7 buts (4 %).

**1. Risque pris.** 70 % des pertes suivent une décision du porteur (4 s au plus), 30 % non (contrôle raté, tacle à la réception). Pression à la décision : 1 adversaire à 5 m dans 54 % des décisions près de son but, 2 ou plus dans 38 % ; pertes : 50 % et 45 %. **La chance réelle à la décision (calculée aux vraies positions, pas celle que perçoit le porteur : réserve A1 de l'expert) suit l'issue réelle** : passes au sol à 0,9-1,0 gardées à 96 % (n = 11 620), 0,8-0,9 à 87 % (1 695), 0,7-0,8 à 78 % (1 217), 0,6-0,7 à 70 % (168) ; conduites 0,9-1,0 gardées à 96 % (4 100). Mais **217 passes à 10-20 % de chance réelle sont jouées près de son but (2,2 par match, 24 % gardées)** : toutes sous pression (1 adversaire ou plus à 5 m), alors qu'une passe sûre existait dans 81 % des cas perdus ; 15 buts encaissés.

**2. Solutions offertes.** À la décision, 92 % des porteurs près de leur but ont au moins une passe courte sûre (≥ 85 %), 2,9 en moyenne ; 99 % en ont une à 70 %. Aux décisions suivies d'une perte : 83 % en avaient une (2,3 en moyenne). Qui l'offre : centraux 26 %, milieux 18 %, latéraux 17 %, offensifs 16 %, gardien 12 %, milieux défensifs 11 %. Où : à hauteur 44 % (dont écartée 18 %), derrière 26 %, devant 31 %. **Le soutien existe ; il est surtout latéral ou en retrait.**

**3. Jeu long.** Le seuil « réussite en l'air ≥ 70 % vers un coéquipier à plus de 25 m » est presque toujours atteint (98 % des décisions) : il ne discrimine pas. Plus parlant : le moteur envisage la relance longue dans 53 % des décisions près de son but (zone de construction), la valorise au-dessus du choix fait dans 3 % (16 % des décisions suivies d'une perte) et la joue dans 3 %. Sans passe sûre et sans jouer long : 7 % des décisions, 9 % des pertes. **Jouer plus long n'est pas la correction** : la relance longue est déjà la perte la plus grave (14 % suivies d'un but, 25 % quand elle vient du gardien).

**Part de chaque cause dans les 1,82 but par match qui suivent une perte près de son but :**

| Cause | Buts par match | Part |
|---|---|---|
| Relance longue choisie et perdue (gardien surtout) | 0,50 | 27 % |
| Sans décision (contrôle raté, tacle à la réception) | 0,48 | 26 % |
| Choix risqué alors qu'une passe sûre existait | 0,38 | 21 % |
| Passe sûre (≥ 85 %) perdue (exécution) | 0,38 | 21 % |
| Aucune passe sûre, jeu long jouable ignoré | 0,08 | 4 % |
| Aucune passe sûre ni jeu long | 0,00 | 0 % |

Par type : passe au sol interceptée 0,74, relance longue interceptée 0,50, contrôle raté 0,24, sortie de but interceptée 0,15, conduite perdue 0,11.

**Repères réels.**
- Pertes dans son tiers défensif par match : non trouvé. Le plus proche : récupérations hautes (dans les 40 m du but adverse) 16,7 par match en Premier League 2023/24, 14,6 en 2024/25, 11,5 en 2025/26 ; 14,9 à 17 % finissent en tir (Opta Analyst : https://theanalyst.com/articles/premier-league-teams-still-more-direct-2025-26 ; https://www.premierleague.com/en/news/4426039/opta-analyst-on-long-balls-long-throws-key-tactical-trends-spotted-in-2025-26-season). Le moteur : 24,9 à 35 m.
- Buts après une récupération haute : environ 0,3 par match (Premier League 2024/25) ; erreurs menant à un but : 0,48 par match en 2024/25, 0,32 en 2023/24, 0,2 en 2021/22 (Opta Analyst : https://theanalyst.com/articles/premier-league-2023-24-most-error-prone-teams). Le moteur : 1,82, environ 4 à 6 fois plus.
- Dribbles des défenseurs centraux : moyenne non trouvée ; les centraux qui dribblent le plus en Europe, environ 1,1 à 1,2 par match (https://www.sportskeeda.com/football/5-centre-backs-dribbles-per-game-last-season). Le moteur compte 43 séquences de conduite de centraux par match (toutes zones, conduite simple comprise, non comparable à un dribble) ; la conduite ne fait que 6 % des pertes près de son but : **ce n'est pas la cause principale**.

## Conclusion et priorités proposées au propriétaire (aucun réglage ici)

Le moteur perd le ballon environ 1,5 à 2 fois trop souvent près de son but, et chaque perte coûte environ 4 fois trop cher (8 % suivies d'un but contre environ 2 % : 15 % de tirs × 13 % de réussite). Le porteur ne manque pas de solutions et la chance réelle de ses passes suit l'issue réelle : les buts viennent surtout **des relances du gardien**, **de passes très risquées jouées sous pression alors qu'une passe sûre existait**, et **de la gravité de toute perte** (un but dans 33 % des pertes à 12 m ou moins de son but).

1. **`v2-collectif/15e` (remises du gardien, court ou long)**, élargi aux relances longues du gardien en jeu : 0,50 but par match sur relance longue perdue ; gardien 23 % des pertes, 17 % suivies d'un but. À instruire : où la relance longue du gardien est perdue et pourquoi elle est si grave (gardien hors de son but, bloc étiré).
2. **Ticket nouveau : prudence du porteur près de son but** : coût d'une perte près de son but dans la valeur d'une passe (`decision.option_value`) ; cibles : 0,38 but par match en choix risqué, 2,2 passes par match à 10-20 % de chance réelle. **Préalable (réserve A1 de l'expert)** : séparer perception (adversaires non vus, `unseen`), bruit de décision (`best`, `gap` du journal) et valorisation (`option_value`), par exemple en recalculant la chance sur les adversaires perçus, avant de toucher à `option_value`.
3. **Ticket nouveau (diagnostic) : gravité d'une perte près de son but** : repli et contre-pressing après la perte, tirs et buts dans les 15 s ; environ 4 fois trop de buts par perte, toutes causes confondues. Il pèse probablement plus sur les 6,2 buts par match que les causes ci-dessus.
4. **`v2-collectif/27` (pressing et solutions de passe)**, réceptions sous pression : 0,48 but par match sans décision (contrôle raté, tacle).
5. **`v2-realisme/25c`, `25d`, `25a`, `25i` (soutien) et `v2-collectif/15c` (jeu long des défenseurs)** : priorité basse ; la passe sûre existe dans 92 % des décisions, le jeu long ignoré ne coûte que 0,08 but par match. `25c` et `25d` pourront viser des solutions plus souvent devant (31 % aujourd'hui).

Limites : le seuil « jeu long jouable » ne discrimine pas (98 %) ; la relance longue n'est pas calibrée ici (le second ballon perdu ne laisse pas toujours de perte au journal) ; les pertes sans décision sont placées à l'image enregistrée la plus proche (1 s) ; 100 matchs de Ligue 1 seulement.

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé)
- [x] Relevé de 100 matchs (PC) : pertes dans son tiers par type, poste et zone ; buts encaissés dans les 15 s ; solutions sûres disponibles et qui les offre ; passe longue possible ou non
- [x] Repères réels sourcés ou « non trouvé »
- [x] Rapport : part de chaque cause, ordre de priorité des tickets de correction proposé au propriétaire
- [x] Suite complète au compte attendu ; durée réelle relevée : 3 877 passés, 5 ignorés (NLG), en parallèle, 2 min 04 (PC, 01/12/2026) = 3 872 du 43i + 5 tests du relevé ; travail effectif environ 2 h 10 pour 2 h 20 estimées (écart inférieur à 30 %) ; temps machine : série 15,3 min pour 11 prévues (un match relevé coûte environ 110 s par processus au lieu de 80)

## Comments

- 01/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ.
  - A1 (réserve) : la chance relevée est calculée aux vraies positions, pas sur ce que perçoit le porteur ; la cause « choix risqué » mélange perception, bruit de décision et valorisation. Libellé corrigé dans le rapport ; préalable ajouté à la priorité n° 2. Acceptée par le propriétaire : « J'accepte a1 ».
  - A2 (facultatif) : pertes dont la décision liée est hors de la zone écartées ; perte après une tête rattachée à une décision antérieure. Sous-comptage léger.
  - A3 (facultatif) : unité du repère des récupérations hautes (par match ou par équipe) non précisée ; comparaison à lire comme un ordre de grandeur.
  - QC, réserves non bloquantes : comparaisons réelles approximatives ; JSON de la série hors dépôt (3 chiffres non rejouables depuis le dépôt).
