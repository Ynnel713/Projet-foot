# L18a: Le contournement

**Créé le 07/12/2026** au lancement du lot `L18` (découpage, voir `L18-contournement-et-defenseur-face-au-dribble.md`), sur le modèle du `L17` : un sous-ticket par changement de comportement du moteur, chacun mesuré et figé avant le suivant. **Chantier :** `v2-realisme`. Ticket d'origine : `04g` (`.scratch/v2-realisme/issues/04g-duel-contournement.md`).

**Blocked by:** aucun. **Bloque :** `L18b` (état du défenseur face au dribble, ticket `04r`) ; `L19`, `L66` (volet b), `L76`.

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 50 min |
| Tests unitaires et comportementaux | 30 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **2 h 05** |

Confiance : moyenne. Temps machine, hors total : deux séries de 100 matchs (environ 10 min chacune), suite complète (environ 4 min).

**Status:** livré (07/12/2026), validé expert + QC

### Ce qui change dans le jeu

Face à un adversaire de champ à moins de 2 m, devant lui (à au plus 60° de son sens d'attaque ; jamais le gardien), le porteur a une option de plus : le contourner d'un côté en accélérant (`decision.take_on_options`, type d'action `take_on`). Il vise un point 2 m derrière le défenseur dans leur axe et 1,5 m sur le côté ; un côté n'est offert que si ce point est dans le terrain et libre des autres adversaires (même règle que l'espace libre de la conduite, `free_point` : il y arrive, balle au pied, 0,3 s avant eux). Chaque côté reçoit sa valeur dans la monnaie commune (chance de réussir × danger du point visé, moins la perte sur place pondérée), réelle et perçue (08d) ; le porteur prend ce qu'il croit le meilleur, comme toute option (Decisions, Composure, Anticipation).

Résolution à la décision, sur l'état réel, avec la même fonction qu'au choix (`duel.take_on_probability`, flux DUEL) :
- **réussi** : sa conduite repart vers le point visé (la touche pousse le ballon derrière le défenseur) ; le défenseur est déséquilibré 0,5 s (`unsettled_until_s` : ni tacle ni contact du ballon), il garde son élan, la physique fait le reste (version simple, généralisée au `L18b`) ;
- **raté** : ballon perdu selon le `04b` (`lost_carry_outcome`) : pris par l'adversaire au contact, ou touche trop longue ; perte tracée « contournement ».

Journal : événement `contournement` (porteur, défenseur, « réussi » ou « raté », « , dans sa surface » si tenté dans sa surface), exposé par l'API (`events`) ; banc : contournements par équipe et par match, part réussie, tentés dans sa surface.

### Constantes proposées (07/12/2026), validées par délégation du propriétaire

Citation du propriétaire (03/12/2026) : « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ». Analyse de ses suggestions du 07/12/2026 (types de dribble, côté, Decisions dans sa surface) : `L18`, section « suggestions du propriétaire » ; le propriétaire a répondu « Oui, code le 04g » (07/12/2026).

| Constante | Valeur | Raison |
|---|---|---|
| `TAKE_ON_RANGE_M` | 2,0 m | défenseur « à portée » : au-delà de la distance d'arrêt du presseur (0,8 à 1,6 m, Aggression) |
| `TAKE_ON_FRONT_DEG` | 60° | défenseur devant, dans son sens d'attaque |
| `TAKE_ON_BEYOND_M`, `TAKE_ON_SIDE_M` | 2,0 m, 1,5 m | point visé juste derrière le défenseur, hors de sa jambe |
| `TAKE_ON_BASELINE` | 0,45 | réussite à notes égales, Dribbling contre Tackling sur la courbe de duel partagée |
| `TAKE_ON_SPEED_*` | + 6 % par m/s au-dessus de 2 m/s de vitesse relative dans l'axe, bornée 0,7 à 1,3 | porteur lancé, défenseur arrêté ou qui se jette : plus ; défenseur qui recule à son allure (jockey) : moins |
| `TAKE_ON_BEATEN_S` | 0,5 s | déséquilibre initial du battu (version simple, `L18b`) |
| borne de la chance | 0,95 | même plafond que les duels (`duel_probability`, `max_prob`) ; ajoutée au tableau sur la remarque A4 de l'expert |

Chiffres réels : environ 18 dribbles tentés par équipe et par match en Premier League, réussite environ 37 % depuis 2022-23 (Opta ; The Analyst 2025-26 : 36,7 %), 51 à 56 % de 2015-16 à 2021-22 (définition changée) ; [withqwerty](https://withqwerty-www.pages.dev/footnotes/the-enclosure), [The Analyst](https://theanalyst.com/articles/premier-league-dribblers-stats-2025-26). Le contournement n'est qu'un des gestes comptés comme « take-on » (crochet `L19`, gestes techniques `L76` à venir).

Attributs (R1, `docs/CARTE_ATTRIBUTS_V2.md` à jour) : Dribbling du porteur contre Tackling du défenseur, seuls. Pace et Acceleration agissent par la vitesse réelle, Strength par la collision au passage (11b), Agility par le retour du battu (12a, 12b, 07f) ; aucun nouvel effet. Decisions n'interdit rien dans sa surface : la perte y coûte déjà le plus (`loss_cost`).

## Mesures (PC, 07/12/2026)

100 matchs appariés (graines 0 à 99, `bench_series --processus 19`), avant = `main` (`73002ff`) dans `C:\simulafoot-series\L18-avant`, après = code du ticket. Fichiers : `.scratch/v2-realisme/mesures/L18-avant-100.json`, `L18-04g-apres-100.json`, comparaison `L18-04g-comparaison.log`.

| Indicateur | Avant | Après | Écart apparié (IC 95 %) |
|---|---|---|---|
| contournements par équipe et par match | — | 6,06 | repère réel environ 18 (tous gestes) |
| contournements réussis (part) | — | 64,4 % | repère 37 % (depuis 2022-23) à 56 % |
| contournements dans sa surface par match | — | 0,02 | rares, voulu |
| buts par match | 5,87 | 5,52 | − 0,35 ± 0,65 (bruit) |
| tirs par équipe | 18,77 | 18,13 | − 0,64 ± 0,82 (bruit) |
| passes réussies | 84,82 % | 84,87 % | + 0,05 ± 0,24 pt (bruit) |
| pertes de balle par match | 241,7 | 244,2 | + 2,6 ± 4,1 (bruit) |
| tacles par match | 41,86 | 42,30 | + 0,44 ± 1,1 (bruit) |
| fautes par match | 22,96 | 22,48 | − 0,48 ± 0,98 (bruit) |

Lecture : le geste existe et reste choisi avec discernement (0,5 % des décisions, presque jamais dans sa surface) ; aucun indicateur global ne sort du bruit. Réussite haute (64 %) : le porteur ne le tente que quand la chance et l'espace sont bons (effet de sélection) ; le `L18b` ajoute la lecture du défenseur (distance, appuis, orientation, Anticipation) qui la rend plus difficile face à un défenseur bien placé. Volume et réussite à recaler à la calibration (`L80`), avec les autres gestes.

Déterminisme (PC) : deux séries de 2 matchs, mêmes empreintes (`90ca50f1925fffce`).

## Tests

`tests/test_v2engine_contournement.py` (6) : Dribbling et Tackling déplacent la chance, jamais 0 ni 1 ; porteur lancé : défenseur qui se jette ≥ arrêté > qui recule ; défenseur à portée, devant, jamais le gardien ; deux côtés en jeu ouvert, côté couvert retiré ; côté hors du terrain retiré ; défenseur battu déséquilibré et geste tracé.

Suite complète (PC, 07/12/2026, en parallèle, 3 min 35) : **4 213 passés, 5 ignorés** (NLG, venv absent), soit 4 207 + 6.

## Points à vérifier à l'écran

Le geste n'a pas d'étiquette à l'écran (le journal est exposé par l'API, l'interface ne l'affiche pas, comme le duel d'épaule) : il se voit par le ballon poussé derrière le défenseur et le défenseur qui continue sa course.

## Acceptance criteria

- [x] Constantes produit et chiffres réels (sourcés) validés par le propriétaire avant le code (délégation du 03/12/2026, « Oui, code le 04g » du 07/12/2026)
- [x] Geste tracé (journal, API) ; affiché par le mouvement du ballon et du défenseur (pas d'étiquette, voir ci-dessus)
- [x] Effet de Dribbling et de Tackling mesuré en scène A/B
- [x] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage ; tests de rayon et de garde verts
- [x] Durée réelle relevée, comparée à l'estimation : environ 2 h 10 pour 2 h 05 estimées (+ 4 %)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions
- [x] Suite V2 verte ; V1 inchangée ; compte de la suite complète comparé à l'attendu

## Comments

- **07/12/2026, passage 1.** Expert : `APPROVED_WITH_RESERVATIONS`. QC : `VALIDÉ`. Clôture : VALIDÉ (réserves acceptées).
  - A1 (réserve) : réussite 64,4 % et volume 6,06 par équipe et par match loin des repères (37 à 56 % ; environ 18 tous gestes) ; à ramener dans 37-56 % au `L18b` ou au `L80`.
  - A2 (réserve) : élimination du défenseur non mesurée (déséquilibre sans effet sur son mouvement, passage en 0,76 s contre 0,5 s de déséquilibre, nouveau contournement possible contre le même défenseur 0,5 s après) ; au `L18b` : mesurer la reprise par le même défenseur dans les 1,5 s et la part des réussis qui atteignent le point visé, corriger si elle est élevée.
  - A3 (facultatif) : défenseur et côté choisis sur les positions réelles, à aligner sur la perception si elle est durcie. A4 (facultatif) : borne 0,95 ajoutée au tableau.
  - Réserves A1 et A2 acceptées par le propriétaire le 07/12/2026 : « J'accepte ».
  - Durée réelle : environ 2 h 10 (estimation 2 h 05, + 4 %).
