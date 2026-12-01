# 43f: Validation de l'attaque de la surface sur centre

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026 : « il n'y a pas beaucoup de centres pour le moment dans le moteur et j'aimerais corriger ça avant de continuer le chantier des têtes »). **Priorité :** P1. **Catégorie :** validation.

**What to build:** rapport sur 50 matchs (graines d'audit), avec le script du `43a` : entrées dans la zone de centre, coéquipiers dans la surface au moment d'un centre possible (avant le `43a` / après le `43e`), centres par équipe, centres réussis, zones occupées, premier contact (tête, pied, défenseur, gardien), tirs et buts sur centre, gestes de la tête (`15c1`), contres encaissés après un centre ; comparaison aux repères réels (sourcés ou « non trouvé »). Diagnostic de la valeur du centre (`LONG_BALL_WON`) : si les cibles existent mais que le centre reste rare parce que l'option est sous-valorisée, ticket à part proposé au propriétaire (pas de réglage ici).

**Attributs :** aucun.

**Blocked by:** `43a` à `43e`. **Bloque :** rien.

**Status:** livré (01/12/2026), validé expert + QC (réserves A1 à A3 acceptées par le propriétaire)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 20 min |
| Tests unitaires et comportementaux | 10 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **1 h 15** |

Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 45 min).

## Acceptance criteria

- [x] Rapport sur 50 matchs ; écarts aux repères réels expliqués, sans réglage (moteur inchangé : aucun fichier de `v2engine/` modifié ; mêmes 50 scores avec l'ancien et le nouveau relevé)
- [x] Constats hors périmètre proposés au propriétaire en tickets séparés (voir « Suites proposées »)
- [x] Durée réelle relevée (clôture)

## Comments

**Réalisation (01/12/2026, PC).** Branche `claude/v2-realisme-43f`, partie de `main` (`26b5eaa`). Seul code touché : `scripts/mesure_centres.py`, relevé du premier contact après un centre (`CrossProbe._first_contacts`, lu dans la trace : `headers` du 15c1 et `receptions` ; fenêtre de mesure `CROSS_CONTACT_WINDOW_S` = 4 s, paramètre de mesure sans effet sur le jeu), et un test (`tests/test_mesure_centres.py`, classement des cinq cas).

**Séries (PC, 19 processus, graines d'audit `AUDIT_SEED + 0..49`).**
- « Avant 43a » : worktree de `f4cb5ca` (`fusion-sur-main/05a` : relevé du `43a` présent, règle d'attaque de la surface absente), `scripts.mesure_centres 50`, 8,5 min ; `.scratch/v2-realisme/mesures/43f-centres-avant.txt`.
- « Après 43e » : `26b5eaa` + relevé du premier contact, 6,3 min ; `43f-centres-apres.txt`. Une première série sans ce relevé donne les mêmes 50 scores (moteur inchangé par le relevé).
- Banc complet « après » : `scripts.bench_series 50`, environ 10 min ; `43f-banc-apres.txt` (premier banc mesuré sur le PC pour ce chantier : à ne pas comparer aux valeurs cloud des `43b2` à `43e`).

**Avant / après (50 matchs chacun, PC).**

| Indicateur | Avant 43a | Après 43e | Repère réel |
|---|---|---|---|
| Centres par équipe et par match | 1,26 | **3,57** | environ 12 (23,8 par match en Premier League, plus bas historique ; [premierleague.com](https://premierleague.com/news/2917776)) |
| Centres réussis (relevé : premier contrôle par l'équipe du centreur) | 30,2 % | 26,3 % | 18 % (Premier League, PFF) à 23,5 % (cinq grands championnats, Soccerment) |
| Centres suivis d'un tir en 5 s | 11,1 % | 12,3 % | non trouvé |
| Buts sur centre (part des buts) | 1,3 % | **6,0 %** | environ 13 % des buts sur centre dans le jeu (Bundesliga, données 2015, Spielverlagerung) |
| Entrées dans la zone de centre, par équipe et par match | 35,1 | 31,1 | non trouvé |
| Coéquipiers dans la surface à l'entrée | 0,26 | 0,41 | non trouvé |
| … à 1 s / 2 s / 3 s | 0,29 / 0,33 / 0,46 | 0,58 / 0,77 / 1,24 | non trouvé |
| … au départ du centre | 1,40 | 1,91 | non trouvé |
| Entrées sans cible (aucun coéquipier dans la surface) | 80,5 % | 72,0 % | non trouvé |
| Cible présente, autre option préférée | 15,9 % | 15,9 % | non trouvé |
| Écart de valeur, option choisie − meilleur centre (cible présente, autre option) | + 0,007 | − 0,004 | — |
| Issue de l'entrée : centre | 3,6 % | 11,5 % | — |

**Après 43e, détail (50 matchs, PC).**
- Zones occupées au départ du centre : 0,85 en moyenne (premier poteau 23 % des centres, second poteau 26 %, point de penalty 22 %, retrait 13 %) ; à l'arrivée : 0,69.
- Premier contact **réussi** dans les 4 s (têtes et contrôles réussis seulement : un contrôle raté ne laisse pas de `ReceptionEvent`, il est attribué au contact réussi suivant ou rangé dans « aucun contact » ; biais de taille inconnue, réserve A2 de l'expert) : défenseur du pied 39,2 %, défenseur de la tête 30,3 %, attaquant de la tête 19,0 %, attaquant du pied 1,7 %, gardien 0 %, aucun contact (sortie, ballon libre) 9,8 %.
- Geste de la tête de l'attaquant au premier contact (`15c1`) : amorti 67,6 %, tir 27,9 %, remise 4,4 %. Du défenseur : remise 41,7 %, dégagement 37,0 %, amorti 21,3 %.
- Banc : centres réussis 21,9 % (définition du banc), ballons aériens issus d'un centre 7,1 par match, tous disputés, 2,3 duels aériens par match ; garde pendant l'attaque de la surface : 6,9 joueurs de champ derrière le ballon ; tirs et buts encaissés dans les 15 s après un centre : 0 et 0 sur 50 matchs. 0 sur 357 centres, non contredit sur le match 0 (2 centres : le compteur voit les centres et les tirs, aucun tir adverse dans la fenêtre). Plausible, puisque l'équipe qui subit le centre repart de sa surface, mais peu probable si le vrai taux atteignait 1 % (P(0) ≈ 3 %, réserve A3 de l'expert) ; contre-calcul indépendant sur les 50 matchs non fait. Repère réel non trouvé.

**Lecture.**
- Les `43b` à `43e` ont presque triplé les centres (1,26 → 3,57) et quadruplé la part des buts sur centre (1,3 % → 6,0 %). Le volume reste environ trois fois sous le repère réel, la part des buts environ deux fois.
- La réussite est de 26,3 % au premier contrôle par l'équipe du centreur (relevé), au-dessus de la fourchette réelle (18 à 23,5 %), et de 21,9 % selon la définition du banc, dans la fourchette ; les définitions réelles (Opta : centre dévié ou dégagé = raté) sont plus strictes. L'écart de volume n'est donc pas une question de qualité du centre.
- **Diagnostic de la valeur du centre (`LONG_BALL_WON`) : non tranché.** Quand une cible existe et qu'une autre option est préférée (15,9 % des entrées, sans changement), l'option choisie vaut en moyenne autant que le meilleur centre (− 0,004). Le centre est donc à la marge : une légère sous-estimation suffirait à lui faire perdre la plupart de ces arbitrages (réserve A1 de l'expert). Savoir s'il est sous-valorisé demande une calibration, non mesurée ici : valeur prédite comparée au rendement réalisé (ballon gardé, tir dans les 5 s) du centre et de l'option choisie. Proposée au propriétaire comme suite possible, après le `43g`. Le frein principal est l'absence de cible au moment où le porteur décide : 72 % des entrées, alors que les coéquipiers arrivent ensuite (0,41 à l'entrée, 1,24 à 3 s). C'est le sujet du `43g` (le centreur voit les coureurs qui vont entrer dans la surface).
- Le premier contact est d'abord défensif (70 % pour la défense). L'attaquant qui gagne la tête l'amortit deux fois sur trois au lieu de tirer : cela pèse sur les buts sur centre.
- Aucun gardien ne prend un centre en premier sur 357 centres. Les gardiens passent par le même chemin de contact que les joueurs de champ (`match.py`, contrôle avec `poste == "GK"`), donc le 0 % est réel. Repère réel non trouvé ; en match réel, un gardien sort sur une part des centres.

**Suites proposées au propriétaire (tickets séparés, pas de réglage ici).**
1. `43g` (déjà ouvert) : le centreur compte les coureurs qui vont entrer dans la surface. Frein principal mesuré ici.
2. À créer si le propriétaire l'accepte : geste de la tête offensif sur centre. L'attaquant amortit 68 % de ses têtes au premier contact ; à confronter au repère réel (non trouvé ici) avant toute constante.
3. À créer si le propriétaire l'accepte : sortie du gardien sur centre (aucun centre pris par le gardien en premier contact).
4. À créer si le propriétaire l'accepte, après le `43g` : calibration de la valeur du centre (`LONG_BALL_WON`), valeur prédite comparée au rendement réalisé.

**Revue de clôture, passage 1 (01/12/2026).** Expert : APPROVED_WITH_RESERVATIONS. A1 [réserve] : diagnostic de valeur présenté comme tranché, reformulé « non tranché » et calibration proposée. A2 [réserve] : premier contact limité aux touches réussies, précisé dans le texte. A3 [réserve] : 0 contre sur 357 centres appuyé sur un seul match, phrase atténuée. A4 [facultatif] : définition de la réussite précisée. Le texte du ticket est corrigé en conséquence ; le code n'a pas changé. Réserves A1 à A3 acceptées par le propriétaire le 01/12/2026 : « J'accepte A1 à A3 ». QC : VALIDÉ (réserve cosmétique : deux lignes vides avant `_first_contacts`, laissée pour ne pas rouvrir la revue). Clôture journalisée : VALIDÉ.

**Durée réelle (01/12/2026).** Analyse 20 min, développement 25 min, tests 10 min, intégration et vérifications 40 min (rapport, repères réels, diagnostic du compteur des contres, revue et corrections du texte) : **1 h 35** contre 1 h 15 estimée, soit + 27 % (sous le seuil de 30 %). Durée non chronométrée, estimée après coup. Temps machine, hors total : trois relevés de 50 matchs (8,5, 6,3 et 6,3 min), un banc de 50 matchs (environ 10 min), une suite complète (2 min 17).
